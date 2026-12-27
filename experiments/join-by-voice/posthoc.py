"""Looks chosen after the score. None can change the verdict. python3 -I posthoc.py S19A.csv"""
import random
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as S

rows, both = S.load(sys.argv[1])
cs, _ = S.cues(rows, both)
gr = S.groups(cs)
y = [S.joined(c) for c in cs]
p = S.baseline(cs, y)
real = S.fit
print("How the penalty of the baseline is written (score: 1 on b^2 / 2)")
for lam in (0.0, 0.5, 1.0, 2.0, 4.0):
    S.fit = lambda X, t, lam=lam: real(X, t, lam)
    S.report(f" {lam} on b^2 / 2", cs, gr, y, S.baseline(cs, y), 4999)
S.fit = real
S.report(" no baseline, one chance for all", cs, gr, y, np.full(len(cs), sum(y) / len(y)), 4999)

print("\nThe same voices both ways? Joins less expected of each voice, after (heard) and before (not heard)")
m = S.mirror(rows, both)
gm = S.groups(m)
ym = [c["y"] for c in m]
pm = S.baseline(m, ym)


def left(c, g, y, p):
    out = {}
    for b, v in g.items():
        f = sum(y[i] for i in v) / sum(p[i] for i in v)
        for i in v:
            out[b, c[i]["voice"]] = out.get((b, c[i]["voice"]), 0) + y[i] - f * p[i]
    return out


a, b = left(cs, gr, y, p), left(m, gm, ym, pm)
keys = [k for k in a if k in b]
by = defaultdict(list)
for k in keys:
    by[k[0]].append(k)
obs = sum(a[k] * b[k] for k in keys)
rng, hit, N = random.Random(3), 0, 9999
for _ in range(N):
    s = 0.0
    for ks in by.values():
        q = ks[:]
        rng.shuffle(q)
        s += sum(a[k] * b[j] for k, j in zip(ks, q))
    hit += s >= obs - 1e-9
print(f" {len(keys)} voices in {len(by)} exchanges, same sign in {sum(a[k] * b[k] > 0 for k in keys)}, "
      f"opposite in {sum(a[k] * b[k] < 0 for k in keys)}, r {np.corrcoef([a[k] for k in keys], [b[k] for k in keys])[0, 1]:+.2f}, "
      f"p {(hit + 1) / (N + 1):.4f} with voices of an exchange dealt again")

print("\nIs it the voice that calls most, or the number 2?")
for name, c, g, t, q in (("after", cs, gr, y, p), ("before", m, gm, ym, pm)):
    for label in ("busiest", "number 2"):
        z = [0, 0.0, 0, 0.0]
        for v in g.values():
            n = defaultdict(int)
            for i in v:
                n[c[i]["voice"]] += 1
            pick = max(sorted(n), key=n.get) if label == "busiest" else "2"
            f = sum(t[i] for i in v) / sum(q[i] for i in v)
            for i in v:
                k = 0 if c[i]["voice"] == pick else 2
                z[k] += t[i]
                z[k + 1] += f * q[i]
        print(f" {name:6} {label:8}: {z[0]} joins, {z[1]:.1f} expected; the other voices {z[2]}, {z[3]:.1f}")

print("\nLike with like: the two activity inputs of the mirror as the only baseline, both ways")
two = [dict(c, x=[c["x"][2], c["x"][3]]) for c in cs]
S.report(" after ", cs, gr, y, S.baseline(two, y), 4999)
S.report(" before", m, gm, ym, pm, 4999)
