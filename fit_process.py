"""Process-technology forecast of Section 7.4 and its sensitivity (v20).
Inputs are the foundry's advertised power reductions at the same speed, each against its stated baseline node,
and volume-production dates assumed from the cited announcements. Writes numbers_v20.json."""
import math, json
# (step, baseline node, year of baseline volume production, year of new node, power reduction at same speed: low, high)
NODES = [("16 to 7 nm", "N16", 2015.5, 2018.3, 0.55, 0.55),
         ("7 to 5 nm",  "N7",  2018.3, 2020.3, 0.30, 0.30),
         ("5 to 3 nm",  "N5",  2020.3, 2022.9, 0.25, 0.30),
         ("3 to 2 nm",  "N3E", 2022.9, 2025.9, 0.25, 0.30)]
NOW = 2026.9
def rate(n):
    mid = (n[4] + n[5]) / 2
    return (n[2] + n[3]) / 2, math.log(1 / (1 - mid)) / (n[3] - n[2])
def fit(nodes):
    pts = [rate(n) for n in nodes]
    tm = sum(p[0] for p in pts) / len(pts); ym = sum(math.log(p[1]) for p in pts) / len(pts)
    slope = sum((p[0] - tm) * (math.log(p[1]) - ym) for p in pts) / sum((p[0] - tm) ** 2 for p in pts)
    tau = -1 / slope; r0 = math.exp(ym + slope * (NOW - tm))
    return dict(r0=r0, tau=tau, halving=math.log(2) * tau, decade=math.exp(r0 * tau * (1 - math.exp(-10 / tau))), ever=math.exp(r0 * tau))
out = {"nodes": NODES, "yearly_percent": [100 * (1 - math.exp(-rate(n)[1])) for n in NODES]}
out["fit_all_four"] = fit(NODES); out["fit_omit_first"] = fit(NODES[1:]); out["fit_last_two"] = fit(NODES[2:])
f = out["fit_all_four"]; r0, tau = f["r0"], f["tau"]
# alternative with the same present rate and initial slope but no finite ceiling: r(t) = r0 / (1 + t/tau)
hyp = lambda t: (1 + t / tau) ** (r0 * tau)
inv = lambda F: tau * (F ** (1 / (r0 * tau)) - 1)          # years for the hyperbolic form to reach a factor F
out["hyperbolic"] = dict(decade=hyp(10), exponent=r0 * tau)
out["constant_latest"] = [(1 / 0.75) ** (10 / 3), (1 / 0.70) ** (10 / 3)]
# factors needed for the cheapest AIME configuration (1.5 Wh) to reach a ratio of 0.01, by human comparator
comp = {"cohort mean (9.52 Wh)": 1.5 / 9.52, "student with 15 correct (4 Wh)": 1.5 / 4.0, "student with 12 correct (5 Wh)": 1.5 / 5.0}
out["thresholds"] = {}
for k, psi in comp.items():
    F = psi / 0.01
    out["thresholds"][k] = dict(ratio=psi, factor=F, years_constant=[3 * math.log(F) / math.log(1 / 0.70), 3 * math.log(F) / math.log(1 / 0.75)],
                                years_hyperbolic=inv(F), reached_by_exponential_fits={n: out[n]["ever"] >= F for n in ("fit_all_four", "fit_omit_first", "fit_last_two")})
# precision: gain in energy when a share s of energy scales with expert-weight bits (4.25 -> b bits)
out["precision"] = {f"s={s}, b={b}": 1 / ((1 - s) + s * b / 4.25) for s in (0.5, 1.0) for b in (2.0, 1.58, 1.0)}
# frozen-workload forecast for late 2036: cheapest board, AIME 2025/26 at >= 80%, saturated serving, 1.5 Wh per correct answer in 2026
out["forecast_2036_Wh"] = dict(same_model_declining=1.5 / f["decade"], same_model_constant=[1.5 / out["constant_latest"][1], 1.5 / out["constant_latest"][0]],
                               best_system_floor=1.5 / (out["constant_latest"][1] * 4.25 / 1.58))
# division of work: budgets and break-even misassignment rate for the six-case illustration (human energy = 1 per case)
for tier, v in (("S", [0.158, 4.16, 46.4, 2.1, 0.52, 1.07]), ("L", [0.011, 0.33, 3.91, 0.14, 0.035, 0.072])):
    H = 1.0; M = sum(v) / 6; O = sum(min(x, 1) for x in v) / 6; G = min(H, M) - O
    G2 = min(sum(max(1 - x, 0) for x in v), sum(max(x - 1, 0) for x in v)) / 6
    D = sum(abs(x - 1) for x in v) / 6
    out["hybrid_" + tier] = dict(H=H, M=M, O=O, G=G, G_identity=G2, sum_abs_diff=D, q_breakeven=G / D)
out["two_family_example"] = dict(H=1 + 10, M=2 + 8, O=min(1, 2) + min(10, 8), G=min(11, 10) - 9)
out["aime_lone_stream_L_switch_pa"] = 0.33
json.dump(out, open("numbers_v20.json", "w"), indent=1)
if __name__ == "__main__":
    for k, v in out.items():
        if k != "nodes": print(k, json.dumps(v, default=float)[:330])
