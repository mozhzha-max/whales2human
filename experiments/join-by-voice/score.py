"""Does the tag wearer join some voices more than others? See plan.md.

    python3 -I experiments/join-by-voice/score.py S19A.csv --exposure   # counts of opportunities, no outcome
    python3 -I experiments/join-by-voice/score.py S19A.csv --power      # planted preferences, no outcome
    python3 -I experiments/join-by-voice/score.py S19A.csv              # the planned score
    python3 -I experiments/join-by-voice/score.py S19A.csv --bound      # which preferences the score leaves out

S19A.csv is dswp-2014-2016-retagged-maor-2025.csv (S19A). Needs numpy.
"""
import argparse
import bisect
import csv
import hashlib
import math
import random
from collections import Counter, defaultdict
from multiprocessing import Pool
from pathlib import Path

import numpy as np

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
PAIRS = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
WINDOW = 1.0      # s, a join is a wearer start in (t, t + WINDOW]
FRESH = 1.0       # s, no other non-wearer start in [t - FRESH, t)
RECENT = 60.0     # s, the wearer's last coda ended at most this long ago
SHARED = 0.005    # s, a cue that shares a click with a wearer coda is dropped
K = 2.0           # prior weight, in expected joins
BLOCK = 6         # cues, for the shuffle that keeps the stretch of the exchange
DAY = {"061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26", "090": "2015-03-31",
       "091": "2015-04-01", "097": "2015-04-07", "100": "2015-04-10", "103": "2016-04-12",
       "106": "2014-04-16", "114": "2014-04-24", "115": "2016-04-24", "119": "2014-04-29",
       "133": "2016-05-12", "134": "2016-05-13"}


def load(path):
    raw = Path(path).read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise SystemExit("unexpected S19A file")
    rows, focal = defaultdict(list), {}
    for line, r in enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()), 2):
        if r["Focal"] not in ("1.0", "0.0"):
            continue                                   # sw133b has no wearer label
        n = int(r["nClicks"])
        clicks = [float(r["TsTo"])]
        for j in range(1, min(n, 41)):
            g = float(r[f"ICI{j}"])
            if g <= 0:
                break
            clicks.append(clicks[-1] + g)
        focal[line] = r["Focal"] == "1.0"
        rows[r["Tag"]].append(dict(line=line, own=focal[line], bout=r["Bout"], voice=r["Whale"],
                                   clicks=clicks, start=clicks[0], end=clicks[-1], n=n))
    both = set()                                       # codas credited to the wearer on two tags
    for r in csv.DictReader(PAIRS.open()):
        a, b = int(r["line"]), int(r["other_line"])
        if r["table"] == "S19A" and focal.get(a) and focal.get(b):
            both |= {a, b}
    return rows, both


def cues(rows, both, keep_shared=False):
    """Opportunities: a non-wearer coda begins while the wearer is silent."""
    out, why = [], Counter()
    for tag in sorted(rows):
        v = sorted(rows[tag], key=lambda r: (r["start"], r["line"]))
        own = [r for r in v if r["own"]]
        oth = [r for r in v if not r["own"]]
        os_, xs = [r["start"] for r in own], [r["start"] for r in oth]
        marks = sorted(c for r in own for c in r["clicks"])
        xe = sorted(r["end"] for r in oth)
        for r in oth:
            t = r["start"]
            if r["n"] < 3 or len(r["clicks"]) < 3:
                why["fewer than three clicks"] += 1
                continue
            i = bisect.bisect_right(os_, t) - 1
            if i < 0 or t - max(o["end"] for o in own[: i + 1]) > RECENT:
                why["no wearer coda in the last 60 s"] += 1
                continue
            last = max(o["end"] for o in own[: i + 1])
            if last >= t:
                why["wearer already calling"] += 1
                continue
            if bisect.bisect_left(xs, t) - bisect.bisect_left(xs, t - FRESH) or xs.count(t) > 1:
                why["another voice began in the last second"] += 1
                continue
            nxt = own[i + 1] if i + 1 < len(own) else None
            if own[i]["line"] in both or (nxt and nxt["line"] in both):
                why["wearer coda credited to two wearers"] += 1
                continue
            shared = False
            for c in r["clicks"]:
                k = bisect.bisect_left(marks, c - SHARED)
                shared |= k < len(marks) and marks[k] <= c + SHARED
            if shared and not keep_shared:
                why["shares a click with a wearer coda"] += 1
                continue
            n10 = bisect.bisect_left(xs, t) - bisect.bisect_left(xs, t - 10)
            n60 = bisect.bisect_left(os_, t) - bisect.bisect_left(os_, t - 60)
            e2 = bisect.bisect_left(xe, t) - bisect.bisect_left(xe, t - 2)
            g = math.log(t - last + 0.5)
            out.append(dict(tag=tag, date=DAY[tag[2:5]], bout=(tag, r["bout"]), voice=r["voice"], t=t,
                            line=r["line"], x=[g, g * g, math.log1p(n10), math.log1p(n60), float(e2 > 0)],
                            nxt=(nxt["start"] - t) if nxt else math.inf,
                            back=min((t - s for s in os_ if s < t), default=math.inf), own=os_))
            why["used"] += 1
    return out, why


def joined(c, lo=0.0, hi=WINDOW):
    k = bisect.bisect_right(c["own"], c["t"] + lo)
    return int(k < len(c["own"]) and c["own"][k] <= c["t"] + hi)


def fit(X, y, ridge=1.0):
    m, s = X.mean(0), X.std(0)
    s[s == 0] = 1
    Z = np.c_[np.ones(len(X)), (X - m) / s]
    P = np.eye(Z.shape[1]) * ridge
    P[0, 0] = 1e-6
    b = np.zeros(Z.shape[1])
    for _ in range(50):
        p = 1 / (1 + np.exp(-Z @ b))
        step = np.linalg.solve((Z * (p * (1 - p))[:, None]).T @ Z + P, Z.T @ (y - p) - P @ b)
        b += step
        if abs(step).max() < 1e-10:
            break
    return lambda Q: 1 / (1 + np.exp(-np.c_[np.ones(len(Q)), (Q - m) / s] @ b))


def baseline(cs, y):
    """Chance of a join from the wearer's own clock and general activity, fitted on other dates."""
    X, y = np.array([c["x"] for c in cs]), np.array(y, float)
    d = np.array([c["date"] for c in cs])
    p = np.zeros(len(cs))
    for day in set(d):
        p[d == day] = fit(X[d != day], y[d != day])(X[d == day])
    return p


def groups(cs):
    """Exchanges with two voices or more that each give two opportunities or more."""
    g = defaultdict(list)
    for i, c in enumerate(cs):
        g[c["bout"]].append(i)
    return {b: sorted(v, key=lambda i: cs[i]["t"]) for b, v in g.items()
            if sum(n > 1 for n in Counter(cs[i]["voice"] for i in v).values()) > 1}


def gain(voices, y, p):
    """Log score of 'as often as this voice so far' less 'as often as anybody here so far'."""
    J, E, jb, eb, out = {}, {}, 0.0, 0.0, []
    for v, yi, pi in zip(voices, y, p):
        rb = (jb + K) / (eb + K)
        rv = (J.get(v, 0.0) + K * rb) / (E.get(v, 0.0) + K)
        a, b = min(0.95, pi * rb), min(0.95, pi * rv)
        out.append(math.log(b / a) if yi else math.log((1 - b) / (1 - a)))
        J[v], E[v] = J.get(v, 0.0) + yi, E.get(v, 0.0) + pi
        jb, eb = jb + yi, eb + pi
    return out


def alike(voices, y, p):
    """Spread of joins between voices: sum over voices of (joins - expected)^2 / expected,
    where expected is the baseline scaled to the joins of the exchange."""
    s = sum(p)
    f = sum(y) / s if s else 0.0
    J, E = defaultdict(float), defaultdict(float)
    for v, yi, pi in zip(voices, y, p):
        J[v] += yi
        E[v] += pi * f
    return sum((J[v] - E[v]) ** 2 / (E[v] + 0.5) for v in J)


def shuffled(voices, rng, block):
    v = list(voices)
    if not block:
        rng.shuffle(v)
        return v
    out, o = [], rng.randrange(block)
    cuts = [0] + list(range(o or block, len(v), block)) + [len(v)]
    for a, b in zip(cuts, cuts[1:]):
        w = v[a:b]
        rng.shuffle(w)
        out += w
    return out


def test(sets, rng, n, block=0):
    """sets: list of (voices, y, p). Observed gain and spread with shares of shuffles as high."""
    G = sum(sum(gain(*s)) for s in sets)
    T = sum(alike(*s) for s in sets)
    cg = ct = 0
    for _ in range(n):
        q = [(shuffled(v, rng, block), y, p) for v, y, p in sets]
        cg += sum(sum(gain(*s)) for s in q) >= G - 1e-9
        ct += sum(alike(*s) for s in q) >= T - 1e-9
    return G, (cg + 1) / (n + 1), T, (ct + 1) / (n + 1)


def mirror(rows, both):
    """The other way round: did the wearer begin in the second BEFORE this voice? No wearer can have heard it."""
    out = []
    for tag in sorted(rows):
        v = sorted(rows[tag], key=lambda r: (r["start"], r["line"]))
        own = [r for r in v if r["own"]]
        os_, xs = [r["start"] for r in own], [r["start"] for r in v if not r["own"]]
        marks = sorted(c for r in own for c in r["clicks"])
        for r in v:
            t = r["start"]
            if r["own"] or r["n"] < 3 or len(r["clicks"]) < 3 or xs.count(t) > 1:
                continue
            i = bisect.bisect_left(os_, t) - 1
            if i < 0 or t - os_[i] > RECENT or own[i]["line"] in both:
                continue
            if bisect.bisect_left(xs, t) - bisect.bisect_left(xs, t - FRESH):
                continue
            if any((k := bisect.bisect_left(marks, c - SHARED)) < len(marks) and marks[k] <= c + SHARED
                   for c in r["clicks"]):
                continue
            n10 = bisect.bisect_left(xs, t) - bisect.bisect_left(xs, t - 10)
            n60 = bisect.bisect_left(os_, t - 1) - bisect.bisect_left(os_, t - 60)
            out.append(dict(tag=tag, date=DAY[tag[2:5]], bout=(tag, r["bout"]), voice=r["voice"], t=t,
                            x=[math.log1p(n10), math.log1p(n60)], y=int(t - os_[i] <= WINDOW)))
    return out


def plant(cs, gr, sd, rng, rate):
    """Joins drawn for real opportunities, with a personal factor exp(N(0, sd)) on the odds of each voice."""
    sets = []
    for idx in gr.values():
        f = {}
        lift = rng.gauss(0, 0.5)                       # exchanges differ as wholes
        ys = []
        for i in idx:
            v = cs[i]["voice"]
            f.setdefault(v, rng.gauss(0, sd))
            q = rate if isinstance(rate, float) else min(0.95, max(0.01, rate[i]))
            o = q / (1 - q) * math.exp(lift + f[v])
            ys.append(int(rng.random() < o / (1 + o)))
        sets.append(([cs[i]["voice"] for i in idx], ys, [rate if isinstance(rate, float) else rate[i] for i in idx]))
    return sets


def spread_p(sets, rng, n):
    T = sum(alike(*s) for s in sets)
    return (1 + sum(sum(alike(shuffled(v, rng, 0), y, p) for v, y, p in sets) >= T - 1e-9 for _ in range(n))) / (n + 1)


def worlds(a):
    cs, gr, sd, p, n, seed = a
    rng = random.Random(seed)
    return [spread_p(plant(cs, gr, sd, rng, p), rng, 199) for _ in range(n)]


def report(name, cs, gr, y, p, n, seed=1):
    sets = [([cs[i]["voice"] for i in v], [y[i] for i in v], [p[i] for i in v]) for v in gr.values()]
    G, pg, T, pt = test(sets, random.Random(seed), n)
    _, pgb, _, ptb = test(sets, random.Random(seed + 1), n, BLOCK)
    m = sum(len(s[0]) for s in sets)
    print(f"{name}: {len(sets)} exchanges, {m} opportunities, {sum(sum(s[1]) for s in sets)} joins, "
          f"spread {T:.2f} p {pt:.4f} (blocks {ptb:.4f}), gain {G:+.2f} nats {G / m:+.4f} each p {pg:.4f} (blocks {pgb:.4f})")
    return G, pg, T, pt, ptb


def main():
    a = argparse.ArgumentParser()
    a.add_argument("csv")
    a.add_argument("--exposure", action="store_true")
    a.add_argument("--power", action="store_true")
    a.add_argument("--bound", action="store_true")
    a.add_argument("--shuffles", type=int, default=4999)
    o = a.parse_args()
    rows, both = load(o.csv)
    cs, why = cues(rows, both)
    gr = groups(cs)
    if o.exposure:
        print(dict(why), "wearer rows on two tags", len(both))
        c = Counter()
        for b, v in gr.items():
            c[cs[v[0]]["date"]] += len(v)
            print(b, dict(Counter(cs[i]["voice"] for i in v)))
        print(len(gr), "exchanges", sum(c.values()), "opportunities", dict(sorted(c.items())))
        return
    if o.power:
        rng = random.Random(11)
        for sd in (0.0, 0.4, 0.6, 0.8, 1.0, 1.3):
            r = [test(plant(cs, gr, sd, rng, 0.2), rng, 99, 0) + test(plant(cs, gr, sd, rng, 0.2), rng, 99, BLOCK)
                 for _ in range(100)]
            print(f"sd {sd}: p <= .05 in", *(f"{n} {sum(x[k] <= .05 for x in r)}%" for n, k in
                  (("spread", 3), ("gain", 1), ("spread in blocks", 7), ("gain in blocks", 5))), flush=True)
        return
    y = [joined(c) for c in cs]
    p = baseline(cs, y)
    if o.bound:
        obs = spread_p([([cs[i]["voice"] for i in v], [y[i] for i in v], [p[i] for i in v]) for v in gr.values()],
                       random.Random(1), 1999)
        print(f"observed p {obs:.4f}")
        with Pool(4) as pool:
            for sd in (0.0, 0.4, 0.6, 0.8, 1.0, 1.2, 1.5, 2.0):
                w = sum(pool.map(worlds, [(cs, gr, sd, list(p), 50, 100 + s) for s in range(4)]), [])
                print(f"sd {sd}: p <= .05 in {sum(x <= .05 for x in w) / len(w):.0%}, "
                      f"p below the observed in {sum(x < obs for x in w) / len(w):.1%} of {len(w)} worlds", flush=True)
        return
    print(dict(why))
    print(f"all opportunities {len(cs)}, joins {sum(y)}, expected {p.sum():.1f}")
    N = o.shuffles
    report("PLANNED", cs, gr, y, p, N)
    print("\nby date")
    days = sorted({cs[v[0]]["date"] for v in gr.values()})
    for d in days:
        report(" " + d, cs, {b: v for b, v in gr.items() if cs[v[0]]["date"] == d}, y, p, 999)
    print("\nwithout one date")
    for d in days:
        report(" -" + d, cs, {b: v for b, v in gr.items() if cs[v[0]]["date"] != d}, y, p, 999)
    print("\nchecks")
    y2 = [joined(c, 0.2, 1.0) for c in cs]
    report("starts 0.2 to 1 s after the cue", cs, gr, y2, baseline(cs, y2), 1999)
    y3 = [joined(c, 1.0, 3.0) for c in cs]
    report("starts 1 to 3 s after the cue", cs, gr, y3, baseline(cs, y3), 1999)
    c4, _ = cues(rows, both, keep_shared=True)
    y4 = [joined(c) for c in c4]
    report("with cues that share a click", c4, groups(c4), y4, baseline(c4, y4), 1999)
    m = mirror(rows, both)
    ym = [c["y"] for c in m]
    report("mirror, wearer began in the second before the voice", m, groups(m), ym, baseline(m, ym), 1999)
    print("\nvoices: opportunities, joins, expected")
    for b, v in gr.items():
        q = defaultdict(lambda: [0, 0, 0.0])
        for i in v:
            z = q[cs[i]["voice"]]
            z[0] += 1
            z[1] += y[i]
            z[2] += float(p[i])
        print(b, {k: (z[0], z[1], round(z[2], 1)) for k, z in q.items()})


if __name__ == "__main__":
    main()
