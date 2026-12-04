"""Label information in human CIFAR-10 decisions, from the CIFAR-10H raw trial file (Peterson et al. 2019).
Same trial set as cifar10h_window.py: attention checks excluded, responses over 10 s excluded (rule fixed beforehand).
Plug-in mutual information I(Y; Yhat) from the 10x10 confusion matrix, H(Y) on the retained trials, energy per attempt
e = P * mean response time (failures included), joules per bit e/I and bits per second I / mean time; the same with the
trials reweighted so that every true class has equal mass (q, e and I recomputed with the same weights).
Uncertainty: 2000 bootstrap draws that resample participants and images together. Writes cifar10h_information.json."""
import csv, json, sys, math, numpy as np
path = sys.argv[1] if len(sys.argv) > 1 else "cifar10h-raw.csv"
P = 20.0
ann, img, rt, y, yh, att = [], [], [], [], [], []
for r in csv.DictReader(open(path)):
    att.append(int(r["is_attn_check"])); ann.append(int(r["annotator_id"])); img.append(int(r["cifar10_test_test_idx"]))
    rt.append(float(r["reaction_time"]) / 1000.0); y.append(int(r["true_label"])); yh.append(int(r["chosen_label"]))
ann, img, rt, y, yh, att = map(np.array, (ann, img, rt, y, yh, att))
m = (att == 0) & (rt <= 10.0)
A, I_, T, Y, YH = ann[m], img[m], rt[m], y[m], yh[m]
def ent(p):
    p = p[p > 0]; return float(-(p * np.log2(p)).sum())
def stats(w):
    C = np.bincount(Y * 10 + YH, weights=w, minlength=100).reshape(10, 10); n = C.sum(); Pj = C / n
    hy, hyh, hj = ent(Pj.sum(1)), ent(Pj.sum(0)), ent(Pj.ravel()); mi = hy + hyh - hj
    q = float(np.trace(C) / n); t = float((w * T).sum() / n); e = P * t
    hb = -q*math.log2(q) - (1-q)*math.log2(1-q); fano = hy - hb - (1-q)*math.log2(9)
    return dict(q=q, mean_s=t, e_J=e, H_Y=hy, I=mi, fano=fano, J_per_bit=e/mi, J_per_bit_lo=e/hy, J_per_bit_hi=e/fano, bits_per_s=mi/t, bits_per_s_lo=fano/t, bits_per_s_hi=hy/t,
                class_share=[float(x) for x in Pj.sum(1)])
one = np.ones(len(T))
cls = np.bincount(Y, minlength=10).astype(float)
bal = (len(T) / 10.0) / cls[Y]                                   # every true class gets equal mass
out = dict(power_W=P, trials=int(len(T)), pooled=stats(one), balanced=stats(bal), bias_bits=81 / (2 * len(T) * math.log(2)))
rng = np.random.default_rng(20261201)
ai = {a: i for i, a in enumerate(np.unique(A))}; ii = {x: i for i, x in enumerate(np.unique(I_))}
ax = np.array([ai[a] for a in A]); ix = np.array([ii[x] for x in I_])
keys = ("I", "J_per_bit", "bits_per_s", "q", "H_Y")
bs = {k: [] for k in keys}
for _ in range(2000):
    wa = np.bincount(rng.integers(0, len(ai), len(ai)), minlength=len(ai)); wi = np.bincount(rng.integers(0, len(ii), len(ii)), minlength=len(ii))
    s = stats((wa[ax] * wi[ix]).astype(float))
    for k in keys: bs[k].append(s[k])
out["ci95"] = {k: [float(x) for x in np.percentile(bs[k], [2.5, 97.5])] for k in keys}
json.dump(out, open("cifar10h_information.json", "w"), indent=1)
for k, v in out.items(): print(k, v)
