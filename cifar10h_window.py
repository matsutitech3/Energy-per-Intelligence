"""Behavioural window for CIFAR-10 from CIFAR-10H (Peterson et al. 2019), raw annotator-level file.
Energy per correct classification at an assumed organ power: P * sum(t_j) / sum(c_j) over ordinary trials.
Attention checks are excluded (the released file already excludes practice trials). Outlier rule declared before
looking at the result: trials longer than 10 s are treated as interruptions and reported both ways.
Bootstrap: participants and images resampled jointly (two-way), 2000 draws. Writes cifar10h_window.json."""
import csv, json, sys, numpy as np
path = sys.argv[1] if len(sys.argv) > 1 else "cifar10h-raw.csv"
P = 20.0
ann, img, rt, ok, att = [], [], [], [], []
for r in csv.DictReader(open(path)):
    att.append(int(r["is_attn_check"])); ann.append(int(r["annotator_id"])); img.append(int(r["cifar10_test_test_idx"]))
    rt.append(float(r["reaction_time"]) / 1000.0); ok.append(int(r["correct_guess"]))
ann, img, rt, ok, att = map(np.array, (ann, img, rt, ok, att))
m = att == 0
A, I, T, C = ann[m], img[m], rt[m], ok[m]
def stat(T, C): return dict(trials=int(len(T)), accuracy=float(C.mean()), mean_s=float(T.mean()), median_s=float(np.median(T)),
                            s_per_correct=float(T.sum() / C.sum()), J_per_correct=float(P * T.sum() / C.sum()))
out = dict(power_W=P, annotators=int(len(set(A))), images=int(len(set(I))), attention_checks_excluded=int((~m).sum()),
           all=stat(T, C), q=[float(x) for x in np.percentile(T, [5, 25, 50, 75, 95, 99])], max_s=float(T.max()))
k = T <= 10.0
out["le10s"] = stat(T[k], C[k]); out["share_over_10s"] = float(1 - k.mean())
# fastest quartile of participants by median time, as a lower behavioural reference
ids = np.unique(A); med = np.array([np.median(T[A == a]) for a in ids])
fast = np.isin(A, ids[med <= np.percentile(med, 25)])
out["fast_quartile"] = stat(T[fast & k], C[fast & k])
out["participant_median_s"] = [float(x) for x in np.percentile(med, [5, 25, 50, 75, 95])]
# two-way bootstrap on the <=10 s set
rng = np.random.default_rng(20261130)
Ak, Ik, Tk, Ck = A[k], I[k], T[k], C[k]
ai = {a: i for i, a in enumerate(np.unique(Ak))}; ii = {x: i for i, x in enumerate(np.unique(Ik))}
ax = np.array([ai[a] for a in Ak]); ix = np.array([ii[x] for x in Ik])
bs = []
for _ in range(2000):
    wa = np.bincount(rng.integers(0, len(ai), len(ai)), minlength=len(ai)); wi = np.bincount(rng.integers(0, len(ii), len(ii)), minlength=len(ii))
    w = wa[ax] * wi[ix]; bs.append(P * (w * Tk).sum() / (w * Ck).sum())
out["le10s"]["J_per_correct_ci95"] = [float(x) for x in np.percentile(bs, [2.5, 97.5])]
json.dump(out, open("cifar10h_window.json", "w"), indent=1)
for k_, v in out.items(): print(k_, v)
