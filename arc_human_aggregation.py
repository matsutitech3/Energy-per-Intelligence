"""ARC-AGI-2 human-time aggregation used in Section 5.6 (parity budget) of the paper.

Provenance: this script was supplied in the third-round referee report (24 November 2026) and is
reproduced here with attribution. The authors have NOT run it: the data host (huggingface.co) is not
reachable from the authors' build environment. The referee reports, on the public file:
  115 task IDs, 392 sessions, 1,118 session-task groups; credit totals 473 and 388;
  equal-task estimates 539.647 s and 654.172 s per credited task;
  2.5th-97.5th percentiles over 10,000 reweighting draws: 448-655 s and 530-812 s.
Data: https://huggingface.co/datasets/arcprize/arc_agi_2_human_testing (test_pair_attempts.csv)
"""
import numpy as np
import pandas as pd

d = pd.read_csv("test_pair_attempts.csv", dtype={"task_ID": str, "session_ID": str})
d = d[d.task_set.eq("Public Eval")].copy()
d["ok"] = d.correct_submissions.gt(0)
d["early"] = d.ok & d.submissions.le(2)
keys = ["task_ID", "session_ID"]
assert not d.duplicated(keys + ["test_index"]).any()
print("rows", len(d), "ever correct", int(d.ok.sum()), "seconds", d.duration_seconds.sum(),
      "s per solved pair", d.duration_seconds.sum() / d.ok.sum())
g = d.groupby(keys).agg(t=("duration_seconds", "sum"), k=("ok", "sum"), k2=("early", "sum")).reset_index()
need = g.task_ID.map(d.groupby("task_ID").test_index.nunique())
a, a2 = (g.k == need).to_numpy(), (g.k2 == need).to_numpy()
i, tasks = pd.factorize(g.task_ID)
j, sessions = pd.factorize(g.session_ID)
t = g.t.to_numpy()

def estimate(w, u, credit):
    n = np.bincount(i, w)
    sec = np.bincount(i, w * t) / n
    acc = np.bincount(i, w * credit) / n
    return (u @ sec) / (u @ acc)

ones_s, ones_t = np.ones(len(g)), np.ones(len(tasks))
print("groups", len(g), "credits", int(a.sum()), int(a2.sum()))
print("equal-task s per credited task", estimate(ones_s, ones_t, a), estimate(ones_s, ones_t, a2))
rng = np.random.default_rng(20261124)
draws = []
for _ in range(10000):
    w = rng.exponential(size=len(sessions))[j]
    u = rng.exponential(size=len(tasks))
    draws.append([estimate(w, u, b) for b in (a, a2)])
print(np.quantile(draws, [.025, .975], axis=0))


# ---------------------------------------------------------------------------------------------------------
# Round 4 (paper v9): fractional credit, matching the organizer's scoring unit.
# Supplied in the fourth-round referee report, which was generated with ChatGPT (OpenAI), and reproduced with attribution. NOT run by the authors.
# Input: revision 83ef59f157465abdc6f858233ec796bdc485f676 of the dataset above, file test_pair_attempts.csv,
#        SHA-256 d13f1a05580285a04f6bba4dafefdc4fd81a45014c134f6625d1ab625d7deea5 (as reported by the referee).
# Scoring unit: arcprize/arc-agi-benchmarking, commit 78f2d3e, scoring/scoring.py (task score = pairs solved / pairs).
# Expected seconds per unit of credit, in loop order: 539.65, 468.10, 654.17, 559.36.
# Expected fractional budgets (tokens per evaluated task, tiers S / O / L):
#   5,038 / 18,587 / 74,788 and 6,020 / 22,211 / 89,369  (the paper prints 22,210 from the rounded 559.36 s).
def fractional_credit(path="test_pair_attempts.csv", p=0.9416666666666667):
    d = pd.read_csv(path, dtype={"task_ID": str})
    d = d.loc[d.task_set.eq("Public Eval")].copy()
    key = ["task_ID", "session_ID"]
    assert not d.duplicated(key + ["test_index"]).any()
    d["ever"] = d.correct_submissions.gt(0).astype(int)
    d["first2"] = d.correct_submissions.gt((d.submissions - 2).clip(lower=0))
    s = d.groupby(key).agg(t=("duration_seconds", "sum"), ever=("ever", "sum"), first2=("first2", "sum"))
    pair_counts = d.groupby("task_ID").test_index.nunique()
    s["n"] = s.index.get_level_values("task_ID").map(pair_counts)
    assert (len(d), len(s), len(pair_counts), pair_counts.sum()) == (1260, 1118, 115, 161)
    for policy in ["ever", "first2"]:
        for fractional in [False, True]:
            s["credit"] = (s[policy] / s.n if fractional else s[policy].eq(s.n).astype(float))
            by_task = s.groupby(level="task_ID")[["t", "credit"]].mean()
            H = by_task.t.sum() / by_task.credit.sum()
            print(policy, fractional, round(H, 2))
            if fractional:
                print([round(p * power * H / e) for power, e in [(20, 1.75), (115, 30 / 11), (509, 3)]])


if __name__ == "__main__":
    fractional_credit()
