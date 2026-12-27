"""Independent check of experiments/join-by-voice/plan.md, written from the plan's text only.

    python3 -I check.py S19A.csv coda-pairs.csv

Does a tagged whale (the wearer) join some voices of an exchange more than others?
"""
import csv
import hashlib
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict, namedtuple

import numpy as np

SHUFFLES = 4999
SEED = 90210
SHA256 = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
MARCH2 = "061"                       # day number in the tag name sw061b

Coda = namedtuple("Coda", "line tag start end clicks wearer bout whale twice")
# One opportunity: date, exchange (tag, bout), voice, time, baseline inputs, outcomes
Opp = namedtuple("Opp", "date exchange voice t inputs outcome line")


# ---------------------------------------------------------------- reading

def read_codas(table, pairs):
    """All codas by tag, sorted by start. sw133b has no Focal and is left out."""
    rows = {}                        # line number (header = 1) -> row
    with open(table, newline="", encoding="utf-8") as f:
        for i, row in enumerate(csv.DictReader(f)):
            rows[i + 2] = row

    def is_wearer(line):
        return rows[line]["Focal"] != "" and float(rows[line]["Focal"]) == 1

    twice = set()                    # wearer codas credited to the wearer on two tags
    with open(pairs, newline="", encoding="utf-8") as f:
        for p in csv.DictReader(f):
            if p["table"] == "S19A":
                a, b = int(p["line"]), int(p["other_line"])
                if is_wearer(a) and is_wearer(b):
                    twice |= {a, b}

    tags = defaultdict(list)
    for line, row in rows.items():
        if row["Focal"] == "":
            continue
        clicks = [float(row["TsTo"])]
        for k in range(1, 41):
            gap = float(row[f"ICI{k}"] or 0)
            if gap == 0:
                break
            clicks.append(clicks[-1] + gap)
        tags[row["Tag"]].append(Coda(line, row["Tag"], clicks[0], clicks[-1], clicks,
                                     is_wearer(line), row["Bout"], row["Whale"], line in twice))
    for codas in tags.values():
        codas.sort(key=lambda c: (c.start, c.line))
    return tags, len(twice)


# ---------------------------------------------------------------- opportunities

def count_in(starts, lo, hi):
    """How many sorted values lie in [lo, hi)."""
    return bisect_left(starts, hi) - bisect_left(starts, lo)


def shares_click(cue, wearer_clicks):
    for c in cue.clicks:
        i = bisect_left(wearer_clicks, c)
        if any(abs(w - c) <= 0.005 + 1e-9 for w in wearer_clicks[max(0, i - 1):i + 1]):
            return True
    return False


def opportunities(tags, outcome, keep_shared=False, mirror=False, latest_only=False):
    """outcome = (lo, hi): a wearer coda begins in (t + lo, t + hi]. Ignored for the mirror."""
    opps, removed = [], Counter()
    for tag, codas in tags.items():
        wearer = [c for c in codas if c.wearer]
        others = [c for c in codas if not c.wearer]
        w_start = [c.start for c in wearer]
        o_start = [c.start for c in others]
        o_end = sorted(c.end for c in others)
        w_clicks = sorted(x for c in wearer for x in c.clicks)
        for cue in others:
            t = cue.start
            removed["non-wearer codas"] += 1
            if len(cue.clicks) < 3:                                       # rule 1
                removed["rule 1"] += 1
                continue
            if mirror:
                before = wearer[:bisect_left(w_start, t)]                 # began before t
                if not before or t - before[-1].start > 60:
                    removed["rule 2"] += 1
                    continue
            else:
                before = wearer[:bisect_right(w_start, t)]                # began at or before t
                last_end = max((c.end for c in before), default=None)
                if last_end is None or last_end >= t or t - last_end > 60:  # rule 2
                    removed["rule 2"] += 1
                    continue
            if bisect_right(o_start, t) - bisect_left(o_start, t - 1) > 1:  # rule 3
                removed["rule 3"] += 1
                continue
            near = [before[-1]] if mirror else [before[-1]] + wearer[len(before):len(before) + 1]
            if any(c.twice for c in near):                                # rule 4
                removed["rule 4"] += 1
                continue
            if not keep_shared and shares_click(cue, w_clicks):           # rule 5
                removed["rule 5"] += 1
                continue

            busy = np.log(1 + count_in(o_start, t - 10, t))
            if mirror:
                inputs = [busy, np.log(1 + count_in(w_start, t - 60, t - 1))]
                y = count_in(w_start, t - 1, t) > 0
            else:
                g = np.log(t - last_end + 0.5)
                inputs = [g, g * g, busy, np.log(1 + count_in(w_start, t - 60, t)),
                          float(count_in(o_end, t - 2, t) > 0)]
                lo, hi = outcome
                y = bisect_right(w_start, t + hi) > bisect_right(w_start, t + lo)
                if latest_only and lo > 0:       # other reading: only the FIRST wearer start after t
                    y = y and bisect_right(w_start, t + lo) == len(before)
            opps.append(Opp(tag[2:5], (tag, cue.bout), cue.whale, t, inputs, float(y), cue.line))
    return opps, removed


# ---------------------------------------------------------------- baseline

def fit_logistic(X, y, ridge):
    """Minimises log loss + ridge/2 * slopes^2 + 1e-6/2 * constant^2 by Newton steps."""
    X = np.column_stack([np.ones(len(X)), X])
    pen = np.full(X.shape[1], float(ridge))
    pen[0] = 1e-6
    b = np.zeros(X.shape[1])

    def loss(b):
        z = X @ b
        return np.sum(np.logaddexp(0, z) - y * z) + 0.5 * np.sum(pen * b * b)

    for _ in range(200):
        q = 1 / (1 + np.exp(-(X @ b)))
        step = np.linalg.solve(X.T @ (X * (q * (1 - q))[:, None]) + np.diag(pen),
                               X.T @ (y - q) - pen * b)
        size = 1.0
        while loss(b + size * step) > loss(b) + 1e-12 and size > 1e-6:
            size /= 2
        b = b + size * step
        if np.max(np.abs(step)) < 1e-10:
            break
    return b


def baseline(opps, ridge=1.0, never_train=()):
    """Chance of a join at each opportunity, trained on all other dates."""
    X = np.array([o.inputs for o in opps])
    y = np.array([o.outcome for o in opps])
    date = np.array([o.date for o in opps])
    p = np.zeros(len(opps))
    for d in sorted(set(date)):
        train = (date != d) & ~np.isin(date, list(never_train))
        test = date == d
        mean, sd = X[train].mean(0), X[train].std(0)
        sd[sd == 0] = 1
        b = fit_logistic((X[train] - mean) / sd, y[train], ridge)
        p[test] = 1 / (1 + np.exp(-(b[0] + (X[test] - mean) / sd @ b[1:])))
    return p


# ---------------------------------------------------------------- the two measures

def scored_exchanges(opps, p):
    """{exchange: (voice names, voice index, joins, p) in time order}."""
    groups = defaultdict(list)
    for o, q in zip(opps, p):
        groups[o.exchange].append((o.t, o.line, o.voice, o.outcome, q))
    out = {}
    for ex, g in groups.items():
        g.sort()
        n = Counter(x[2] for x in g)
        if sum(k >= 2 for k in n.values()) >= 2:
            names = sorted(n, key=int)
            out[ex] = (names, np.array([names.index(x[2]) for x in g]),
                       np.array([x[3] for x in g]), np.array([x[4] for x in g]))
    return out


def measures(labels, joins, p, voices):
    """Spread and forecast gain for every row of labels (rows = shuffles)."""
    S, n = labels.shape
    rows = np.arange(S)
    jv, ev = np.zeros((S, voices)), np.zeros((S, voices))
    j = e = 0.0
    gain = np.zeros(S)
    for k in range(n):
        v = labels[:, k]
        r = (j + 2) / (e + 2)
        s = (jv[rows, v] + 2 * r) / (ev[rows, v] + 2)
        anybody = min(0.95, p[k] * r)
        voice = np.minimum(0.95, p[k] * s)
        gain += (np.log(voice) - np.log(anybody)) if joins[k] else (np.log(1 - voice) - np.log(1 - anybody))
        j, e = j + joins[k], e + p[k]
        jv[rows, v] += joins[k]
        ev[rows, v] += p[k]
    expected = j / e * ev
    return ((jv - expected) ** 2 / (expected + 0.5)).sum(1), gain


def shuffled_labels(voice, rng, block):
    """SHUFFLES rows of labels; with block, only inside runs of `block`, first cut random."""
    n = len(voice)
    key = rng.random((SHUFFLES, n))
    if block:
        cut = rng.integers(0, block, size=(SHUFFLES, 1))
        key += (np.arange(n)[None, :] + cut) // block
    return voice[np.argsort(key, axis=1)]


def score(name, exchanges, rng):
    if not exchanges:
        print(f"{name}: no scored exchange")
        return
    seen, free, block = np.zeros(2), np.zeros((2, SHUFFLES)), np.zeros((2, SHUFFLES))
    for names, voice, joins, p in exchanges.values():
        seen += np.array(measures(voice[None, :], joins, p, len(names)))[:, 0]
        free += measures(shuffled_labels(voice, rng, 0), joins, p, len(names))
        block += measures(shuffled_labels(voice, rng, 6), joins, p, len(names))

    def pval(null, i):
        return (1 + np.sum(null[i] >= seen[i] - 1e-9)) / (SHUFFLES + 1)

    n = sum(len(x[1]) for x in exchanges.values())
    joins = int(sum(x[2].sum() for x in exchanges.values()))
    print(f"{name}\n    {len(exchanges)} exchanges, {n} opportunities, {joins} joins,"
          f" sum of p {sum(x[3].sum() for x in exchanges.values()):.2f}\n"
          f"    spread {seen[0]:8.3f}  middle of shuffles {np.median(free[0]):7.3f}"
          f"  p = {pval(free, 0):.4f}  in blocks of six p = {pval(block, 0):.4f}\n"
          f"    gain   {seen[1]:+8.3f}  middle of shuffles {np.median(free[1]):+7.3f}"
          f"  p = {pval(free, 1):.4f}  in blocks of six p = {pval(block, 1):.4f}")


def without(exchanges, date):
    return {k: v for k, v in exchanges.items() if k[0][2:5] != date}


# ---------------------------------------------------------------- main

def main(table, pairs):
    with open(table, "rb") as f:
        print("SHA-256 of the table as pinned:", hashlib.sha256(f.read()).hexdigest() == SHA256)
    tags, twice = read_codas(table, pairs)
    print("wearer codas credited to the wearer on two tags:", twice)
    rng = np.random.default_rng(SEED)

    opps, removed = opportunities(tags, (0, 1))
    p = baseline(opps)
    main_ex = scored_exchanges(opps, p)
    print("removed in order:", dict(removed))
    print(f"opportunities in all {len(opps)}, joins {int(sum(o.outcome for o in opps))}, "
          f"dates {len({o.date for o in opps})}, sum of p {p.sum():.2f}")
    print(f"scored exchanges {len(main_ex)}, opportunities {sum(len(x[1]) for x in main_ex.values())}, "
          f"joins {int(sum(x[2].sum() for x in main_ex.values()))}, "
          f"dates {len({k[0][2:5] for k in main_ex})}, "
          f"on 2 March {sum(len(x[1]) for k, x in main_ex.items() if k[0][2:5] == MARCH2)}\n")

    score("PLANNED: join in (0, 1] s", main_ex, rng)
    score("  without 2 March 2015 (scores dropped, baseline unchanged)", without(main_ex, MARCH2), rng)

    def window(name, **how):
        o, _ = opportunities(tags, how.pop("outcome", (0, 1)), **how)
        ex = scored_exchanges(o, baseline(o))
        print(f"[{len(o)} opportunities in all, {int(sum(x.outcome for x in o))} with the outcome]")
        score(name, ex, rng)
        return ex

    window("0.2 to 1 s: (0.2, 1]", outcome=(0.2, 1))
    window("1 to 3 s: (1, 3]", outcome=(1, 3))
    mirror = window("MIRROR: wearer began in [t - 1, t)", mirror=True)
    score("  mirror without 2 March 2015", without(mirror, MARCH2), rng)
    window("WITH cues that share a click", keep_shared=True)

    print("\nOTHER READINGS")
    score("ridge term b^2 instead of b^2 / 2", scored_exchanges(opps, baseline(opps, ridge=2)), rng)
    score("without 2 March 2015, also not used to train the baseline",
          without(scored_exchanges(opps, baseline(opps, never_train=(MARCH2,))), MARCH2), rng)
    window("1 to 3 s, only if the FIRST wearer start after the cue lies there", outcome=(1, 3), latest_only=True)

    print("\nBY EXCHANGE AND VOICE (planned score)")
    print("tag     exchange voice opportunities joins sum_of_p expected spread_part")
    for (tag, bout), (names, voice, joins, q) in sorted(main_ex.items(), key=lambda x: (x[0][0], int(x[0][1]))):
        f = joins.sum() / q.sum()
        for i, name in enumerate(names):
            m = voice == i
            e = f * q[m].sum()
            print(f"{tag} {bout:>8} {name:>5} {m.sum():>13} {int(joins[m].sum()):>5} {q[m].sum():>8.3f}"
                  f" {e:>8.3f} {(joins[m].sum() - e) ** 2 / (e + 0.5):>11.3f}")


main(sys.argv[1], sys.argv[2])
