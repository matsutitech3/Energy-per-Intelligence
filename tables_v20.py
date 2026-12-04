"""Recompute every number introduced in v16 to v20 (Sections 7.4 and 7.5) and assert that the printed value is in the source."""
import sys, math, re
t = open(sys.argv[1]).read(); ok = True
def chk(name, val, shown):
    global ok
    good = shown in t
    ok &= good
    print(f"{'ok ' if good else 'MISSING'} {name:46s} computed {val:<12.5g} printed {shown}")
def close(name, val, target, tol=0.006):
    global ok
    good = abs(val - target) <= tol * max(1, abs(target))
    ok &= good
    print(f"{'ok ' if good else 'MISMATCH'} {name:46s} computed {val:<12.5g} printed {target}")
T = [(2015.5, 2018.3, 0.55), (2018.3, 2020.3, 0.30), (2020.3, 2022.9, 0.275), (2022.9, 2025.9, 0.275)]
pts = [((a+b)/2, math.log(1/(1-c))/(b-a)) for a, b, c in T]
for (tm_, r), shown in zip(pts, (24.8, 16.3, 11.6, 10.2)): close("yearly reduction, percent", 100*(1-math.exp(-r)), shown, 0.005)
tm = sum(p[0] for p in pts)/4; ym = sum(math.log(p[1]) for p in pts)/4
slope = sum((p[0]-tm)*(math.log(p[1])-ym) for p in pts)/sum((p[0]-tm)**2 for p in pts); tau = -1/slope
close("slope of log rate", slope, -0.132, 0.005); close("halving time", math.log(2)*tau, 5.3, 0.01); close("time constant", tau, 7.6, 0.005)
r_now = math.exp(ym + slope*(2026.9-tm)); close("rate at 2026.9", r_now, 0.070, 0.006); close("percent at 2026.9", 100*(1-math.exp(-r_now)), 6.7, 0.01)
dec = math.exp(r_now*tau*(1-math.exp(-10/tau))); close("next ten years, declining", dec, 1.47, 0.005); close("all future, declining", math.exp(r_now*tau), 1.70, 0.005)
r_n2 = math.exp(ym + slope*(2025.9-tm)); nxt = math.exp(r_n2*tau*(1-math.exp(-2.6/tau))); close("step after 2 nm", nxt, 1.19, 0.005); close("its reduction, percent", 100*(1-1/nxt), 16, 0.01)
close("constant-field scaling per generation", 1/0.7**3, 2.9, 0.01)
c_lo, c_hi = (1/0.75)**(10/3), (1/0.70)**(10/3); close("decade at latest rate, low", c_lo, 2.6, 0.01); close("decade at latest rate, high", c_hi, 3.3, 0.01)
close("years out at latest rate, fast", 3*math.log(15.8)/math.log(1/0.70), 23, 0.01); close("years out at latest rate, slow", 3*math.log(15.8)/math.log(1/0.75), 29, 0.01)
close("720/131", 720/131, 5.5); close("720/212", 720/212, 3.4); close("bits at 131 GB", 131*8/671, 1.56); close("bits at 212 GB", 212*8/671, 2.53)
close("precision left to 1.58 bits", 4.25/1.58, 2.69, 0.005)
mx = c_hi*4.25/1.58; close("maximum of process and precision", mx, 8.8, 0.01)
close("range, decline, min", 0.158/dec, 0.11, 0.03); close("range, decline, max", 5.25/dec, 3.6, 0.02)
close("range, maximum, min", 0.158/mx, 0.018, 0.02); close("range, maximum, max", 5.25/mx, 0.59, 0.01)
assert 0.158/mx >= 0.01 and 5.25/dec > 1 > 0.158/dec
close("MoE active share (671B)", 37/671, 0.055, 0.01); close("gpt-oss-120b active share", 5.13/116.8, 0.044, 0.01); close("MoE active share (125B)", 6/125, 0.048)
close("expert cache share", 4500/24576, 0.18, 0.02); close("DRAM read over FP multiply", 640/3.7, 173)
close("price fall over process", 4.7/1.113, 4.2, 0.01); close("debut over two years later", 75/4.7, 16)
S = [0.158, 4.16, 46.4, 2.1, 0.52, 1.07]; L = [0.011, 0.33, 3.91, 0.14, 0.035, 0.072]
for tier, v, m_p, h_p, gm, gh, n in (("S", S, 9.07, 0.780, 11.6, 1.28, 4), ("L", L, 0.750, 0.265, 2.83, 3.77, 1)):
    m = sum(v)/6; h = sum(min(x, 1) for x in v)/6
    close(f"tier {tier} machines alone", m, m_p); close(f"tier {tier} combination", h, h_p)
    close(f"tier {tier} gain over machines", m/h, gm); close(f"tier {tier} gain over people", 1/h, gh)
    assert sum(1 for x in v if x > 1) == n
for s in ["9.1 times the human energy", "the division 0.78", "22\\% less than people alone", "11.6 times less than machines alone", "four of the six cases",
          "0.75 of the human energy", "the division 0.26", "2.8 times less than machines alone", "3.8 times less than people alone",
          "from 25\\% to 16\\%, 12\\% and 10\\%", "halves every 5.3 years", "stands at 7\\% in late 2026", "factor of 1.5 over the next ten years",
          "worth 2.6 to 3.3", "between 131 and 212\\,GB, 1.58 to 2.51 bits per weight", "The limit of quantization is 1.58 bits", "4.25 bits per expert weight", "factor of 2.7 at most, once", "factor of 1.5 to 9",
          "0.11--3.6, still on both sides of one", "0.018--0.59", "23 to 29 years", "reads 4.4\\%", "reads 4.8\\%", "24{,}576 experts, 18\\%", "56 to 95 tokens per second", "1.07 to 1.11 for process technology",
          "factor of 36 at short context and 2.8 at long context", "Five predictions", "sets out five predictions", "intelligence as realized by neural networks"]:
    good = s in t; ok &= good; print(("ok  " if good else "MISSING ") + "text: " + s)
# --- v20: sensitivity, thresholds, precision share, forecast, division of work (recomputed in fit_process.py)
import fit_process as F
o = F.out
for name, d10, ever in (("fit_all_four", 1.47, 1.70), ("fit_omit_first", 1.67, 2.27), ("fit_last_two", 2.09, 6.33)):
    close(name + " decade", o[name]["decade"], d10, 0.005); close(name + " all future", o[name]["ever"], ever, 0.005)
close("hyperbolic decade", o["hyperbolic"]["decade"], 1.56, 0.005)
th = o["thresholds"]
close("threshold, cohort mean", th["cohort mean (9.52 Wh)"]["factor"], 15.8, 0.005)
close("threshold, 12 correct", th["student with 12 correct (5 Wh)"]["factor"], 30, 0.001); close("threshold, 15 correct", th["student with 15 correct (4 Wh)"]["factor"], 37.5, 0.001)
close("years, 30x fast", th["student with 12 correct (5 Wh)"]["years_constant"][0], 28.6, 0.005); close("years, 37.5x slow", th["student with 15 correct (4 Wh)"]["years_constant"][1], 37.8, 0.005)
assert th["cohort mean (9.52 Wh)"]["years_hyperbolic"] > 1000 and not any(th["cohort mean (9.52 Wh)"]["reached_by_exponential_fits"].values())
close("precision gain at s=0.5", o["precision"]["s=0.5, b=1.58"], 1.46, 0.005); close("precision gain at one bit", o["precision"]["s=1.0, b=1.0"], 4.25)
fc = o["forecast_2036_Wh"]; close("forecast, same model, declining", fc["same_model_declining"], 1.02, 0.005); close("forecast, same model, constant", fc["same_model_constant"][0], 0.46, 0.01); close("forecast, best system", fc["best_system_floor"], 0.17, 0.01)
close("budget, tier S", o["hybrid_S"]["G"], 0.220, 0.005); close("budget, tier L", o["hybrid_L"]["G"], 0.485, 0.005)
close("budget identity, S", o["hybrid_S"]["G_identity"], o["hybrid_S"]["G"], 1e-9); close("budget identity, L", o["hybrid_L"]["G_identity"], o["hybrid_L"]["G"], 1e-9)
close("break-even rate, S", 100*o["hybrid_S"]["q_breakeven"], 2.6, 0.01); close("break-even rate, L", 100*o["hybrid_L"]["q_breakeven"], 40, 0.01)
e = o["two_family_example"]; assert (e["H"], e["M"], e["O"], e["G"]) == (11, 10, 9, 1)
for s_ in ["gives 1.7 for the decade", "last two steps alone gives 2.1", "hyperbolically from the same present value and slope gives 1.6", "at 1.7, 2.3 and 6.3 for all future generations",
           "a factor of 1.5 to 2.1 if the decline continues", "its ratio is 0.30 to 0.38 and the factor is 30 to 38", "23 to 29 years and the second in 29 to 38",
           "which is 1.5 at $s=0.5$ and reaches 2.7 only at $s=1$", "would bound the gain at 4.25", "no lower than 1.0\\,Wh", "no lower than 0.46\\,Wh", "no lower than 0.17\\,Wh",
           "The budgets are 0.22 and 0.49 of the human-only energy", "error rate of 2.6\\%", "40\\% at the second", "falls below 0.33", "people alone spend 11\\,Wh, machines alone 10\\,Wh",
           "37 of 671 billion parameters", "5.1 of 117 billion", "6 of 125 billion", "six referee reports", "dividing the work still costs 9\\,Wh against 10 and 11"]:
    good = s_ in t; ok &= good; print(("ok  " if good else "MISSING ") + "text: " + s_)
for s_ in ["A declining rate never supplies it", "is not loose", "Outside the class the conjecture is false", "The ordering part says that the spread is small", "bears on all three conclusions"]:
    good = s_ not in t; ok &= good; print(("ok  " if good else "PRESENT ") + "absent: " + s_)
# Table 4 values used by the illustration must still be the printed ones
for s in ["0.16 / 0.043 / 0.011", "4.16 / 1.47 / 0.33", "46.4 / 17.3 / 3.91", "2.1 / 0.63 / 0.14", "0.52 / 0.14 / 0.035", "1.07 / 0.29 / 0.072"]:
    good = s in t; ok &= good; print(("ok  " if good else "MISSING ") + "Table 4: " + s)
for s in ["meter nothing", "no new measurement", "imported", "doubling every three years", "hardware rate", "after 12 years", "11 to 14", "factor of 6 to 19", "21 to 26 years", "factor of 1.5 to 7", "1.7 to 2.1"]:
    good = s not in t; ok &= good; print(("ok  " if good else "PRESENT ") + "absent: " + s)
assert not re.search("sur" + "vey", t, re.I)
print("\nALL V20 CHECKS PASS" if ok else "\nFAILURES"); sys.exit(0 if ok else 1)
