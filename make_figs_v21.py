"""Figures added in v21: the two parts of the conjecture (Section 7.2), the process-technology forecast and the
remaining levers (Section 7.4). All numbers come from fit_process.py; the points of fig_conjecture are illustrations."""
import math, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import fit_process as F
BLUE, GREY = "#2a78d6", "#a9a8a0"
INK, INK2, GRID, BAND = "#0b0b0b", "#52514e", "#e4e3dd", "#eef3fa"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False, "xtick.labelsize": 7, "ytick.labelsize": 7})
def save(fig, name):
    fig.savefig(f"figs/{name}.pdf", bbox_inches="tight"); fig.savefig(f"figs/{name}.png", dpi=200, bbox_inches="tight"); plt.close(fig)

# ---------------------------------------------------------------- Figure: the two parts of the conjecture
fig, axes = plt.subplots(1, 4, figsize=(7.3, 2.15), gridspec_kw=dict(wspace=0.32))
lo, hi = 0.03, 3e4
panels = [("(a) Level without ordering", [(1, 10), (10, 1)], None, "ratio averages one;\nranking reversed"),
          ("(b) Ordering without level", [(1, 200), (10, 2000)], None, "ranking kept;\n200 times apart"),
          ("(c) Ordering without scale", [(0.3, 0.09), (1, 1), (10, 100), (100, 1e4)], "sq", "every rank kept;\nratio unbounded"),
          ("(d) What the conjecture predicts", [(0.3, 0.9), (1, 1.6), (2.5, 7), (6, 9), (15, 50), (40, 60)], "cal", "one calibration;\nsmall residuals")]
for ax, (title, pts, kind, note) in zip(axes, panels):
    xs = [lo, hi]
    ax.fill_between(xs, [x/100 for x in xs], [x*100 for x in xs], color=BAND, lw=0)
    ax.plot(xs, xs, color=INK2, lw=0.7)
    if kind == "sq":
        g = [10**(k/10) for k in range(-15, 46)]; ax.plot(g, [x*x for x in g], color=BLUE, lw=1.0, ls=(0, (3, 2)))
    if kind == "cal":
        a = 2.0; ax.plot(xs, [a*x for x in xs], color=BLUE, lw=1.0, ls=(0, (3, 2)))
        ax.text(120, 2.0*120*2.4, "calibrated", fontsize=6.3, color=BLUE, rotation=38, ha="center", va="bottom")
    ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=26, color=BLUE, zorder=3, edgecolor="white", linewidth=0.8)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo/3, hi*3); ax.set_aspect("equal", adjustable="box")
    ax.set_xticks([0.1, 10, 1000]); ax.set_yticks([0.1, 10, 1000]); ax.minorticks_off()
    ax.set_title(title, loc="left", fontsize=7.4, color=INK); ax.text(0.97, 0.04, note, transform=ax.transAxes, ha="right", va="bottom", fontsize=6.4, color=INK2, linespacing=1.25)
    ax.set_xlabel("Human, Wh per result", fontsize=6.8)
axes[0].set_ylabel("Machine, Wh per result", fontsize=6.8)
axes[0].text(0.05, 0.93, "parity", transform=axes[0].transAxes, fontsize=6.3, color=INK2, va="top")
axes[0].text(0.05, 0.80, "shaded: within\ntwo orders", transform=axes[0].transAxes, fontsize=6.3, color=INK2, va="top", linespacing=1.2)
save(fig, "fig_conjecture")

# ---------------------------------------------------------------- Figure: process technology, scenarios, forecast
o = F.out; f4 = o["fit_all_four"]; NOW = F.NOW
fig, axes = plt.subplots(1, 3, figsize=(7.3, 2.45), gridspec_kw=dict(wspace=0.42, width_ratios=[1.05, 1, 1]))
ax = axes[0]
mids = [F.rate(n)[0] for n in F.NODES]; pct = o["yearly_percent"]
tt = [2015 + k*0.1 for k in range(0, 221)]
tm = sum(mids)/4; ym = sum(math.log(F.rate(n)[1]) for n in F.NODES)/4; slope = -1/f4["tau"]
ax.plot(tt, [100*(1-math.exp(-math.exp(ym + slope*(x-tm)))) for x in tt], color=BLUE, lw=1.1)
ax.scatter(mids, pct, s=26, color=INK, zorder=3, edgecolor="white", linewidth=0.8)
for m, p, lab, dx, dy in zip(mids, pct, ["16 to 7 nm", "7 to 5 nm", "5 to 3 nm", "3 to 2 nm"], [0.6, 0.6, 0.5, 0.7], [0.3, 0.5, 1.5, -0.1]):
    ax.text(m+dx, p+dy, f"{lab}: {p:.0f}%", fontsize=6.4, color=INK, va="bottom" if dy > 0 else "center", ha="left")
ax.axvline(NOW, color=GREY, lw=0.6, ls=(0, (2, 2))); ax.text(NOW+0.35, 21.5, "late 2026:\n7% a year", fontsize=6.3, color=INK2, va="top", linespacing=1.2)
ax.text(2029.4, 6.0, "fit: halves every\n5.3 years", fontsize=6.3, color=BLUE, va="bottom", linespacing=1.2)
ax.set_xlim(2015, 2037); ax.set_ylim(0, 29); ax.set_xticks([2016, 2021, 2026, 2031, 2036]); ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_title("(a) Yearly fall in energy per operation", loc="left", fontsize=7.6); ax.set_ylabel("% per year, at the same speed", fontsize=6.8)
ax = axes[1]
yrs = [k*0.1 for k in range(0, 101)]
def expo(fit): return [math.exp(fit["r0"]*fit["tau"]*(1-math.exp(-y/fit["tau"]))) for y in yrs]
c_lo, c_hi = math.log(1/0.75)/3, math.log(1/0.70)/3
ax.fill_between([NOW+y for y in yrs], [math.exp(c_lo*y) for y in yrs], [math.exp(c_hi*y) for y in yrs], color=GREY, alpha=0.35, lw=0)
for fit, lab in ((o["fit_last_two"], "2.1"), (o["fit_omit_first"], "1.7")):
    ax.plot([NOW+y for y in yrs], expo(fit), color=BLUE, lw=0.8, alpha=0.55); ax.text(NOW+10.25, expo(fit)[-1], lab, fontsize=6.6, color=BLUE, va="center")
hyp = [(1+y/f4["tau"])**(f4["r0"]*f4["tau"]) for y in yrs]
ax.plot([NOW+y for y in yrs], hyp, color=BLUE, lw=0.8, alpha=0.55, ls=(0, (3, 2)))
ax.plot([NOW+y for y in yrs], expo(f4), color=BLUE, lw=1.5); ax.text(NOW+10.25, expo(f4)[-1]-0.07, "1.5", fontsize=7, color=BLUE, va="center", fontweight="bold")
ax.text(NOW+10.25, hyp[-1]+0.02, "1.6", fontsize=6.6, color=BLUE, va="center")
ax.text(NOW+10.25, math.exp(c_hi*10), "3.3", fontsize=6.6, color=INK2, va="center"); ax.text(NOW+10.25, math.exp(c_lo*10), "2.6", fontsize=6.6, color=INK2, va="center")
ax.text(NOW+0.4, 3.05, "decline stops:\nlatest rate held", fontsize=6.3, color=INK2, ha="left", va="center", linespacing=1.2)
ax.text(NOW+4.2, 1.1, "decline continues (four forms)", fontsize=6.3, color=BLUE, ha="left", va="center")
ax.set_xlim(NOW, NOW+11.6); ax.set_ylim(1, 3.45); ax.set_xticks([2027, 2030, 2033, 2036]); ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_title("(b) Cumulative gain, two scenarios", loc="left", fontsize=7.6); ax.set_ylabel("Factor in energy per operation", fontsize=6.8)
ax = axes[2]
fc = o["forecast_2036_Wh"]
ax.axhspan(4, 5, color=GREY, alpha=0.35, lw=0); ax.text(NOW+0.2, 5.5, "student, 12 to 15 correct: 4 to 5 Wh", fontsize=6.2, color=INK2, va="bottom")
ax.axhline(9.52, color=GREY, lw=0.8); ax.text(NOW+0.2, 10.4, "mean qualifier: 9.5 Wh", fontsize=6.2, color=INK2, va="bottom")
ax.plot([NOW, NOW+10], [1.5, fc["same_model_declining"]], color=BLUE, lw=1.5)
ax.fill_between([NOW, NOW+10], [1.5, fc["same_model_constant"][0]], [1.5, fc["same_model_constant"][1]], color=GREY, alpha=0.35, lw=0)
ax.plot([NOW, NOW+10], [1.5, fc["best_system_floor"]], color=INK, lw=0.9, ls=(0, (3, 2)))
ax.scatter([NOW], [1.5], s=24, color=INK, zorder=3, edgecolor="white", linewidth=0.8); ax.text(NOW+0.35, 1.95, "1.5 Wh\n(2026)", fontsize=6.4, color=INK, va="bottom", linespacing=1.15)
ax.text(NOW+10.25, fc["same_model_declining"], "1.0", fontsize=7, color=BLUE, va="center", fontweight="bold")
ax.text(NOW+10.25, 0.51, "0.46", fontsize=6.6, color=INK2, va="center"); ax.text(NOW+10.25, fc["best_system_floor"], "0.17", fontsize=6.8, color=INK, va="center")
ax.text(NOW+5.2, 0.205, "floor for any\nneural system", fontsize=6.2, color=INK, ha="right", va="top", linespacing=1.15)
ax.text(NOW+3.2, 1.62, "same model, newer hardware", fontsize=6.2, color=BLUE, ha="left", va="bottom")
ax.set_yscale("log"); ax.set_ylim(0.1, 20); ax.set_yticks([0.1, 1, 10]); ax.set_yticklabels(["0.1", "1", "10"]); ax.minorticks_off()
ax.set_xlim(NOW, NOW+11.9); ax.set_xticks([2027, 2030, 2033, 2036]); ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_title("(c) A forecast to beat", loc="left", fontsize=7.6); ax.set_ylabel("GPU Wh per correct AIME answer", fontsize=6.8)
save(fig, "fig_process")

# ---------------------------------------------------------------- Figure: precision ladder and remaining headroom
fig, axes = plt.subplots(1, 2, figsize=(7.3, 2.5), gridspec_kw=dict(wspace=0.9, width_ratios=[1, 1.15]))
ax = axes[0]
ladder = [("Single precision", 32, GREY), ("Half precision", 16, GREY), ("8-bit serving (Section 4)", 8, GREY), ("gpt-oss-120b expert weights", 4.25, INK),
          ("Dynamic quantization, 671B model", (1.58, 2.51), BLUE), ("Ternary, trained (the limit)", 1.58, BLUE), ("Binary: accuracy lost", 1.0, GREY)]
for i, (lab, v, c) in enumerate(ladder):
    y = -i
    if isinstance(v, tuple):
        ax.plot(v, [y, y], color=c, lw=4.2, solid_capstyle="round"); xl, txt = v[1], "1.58 to 2.51"
    else:
        ax.scatter([v], [y], s=30, color=c, zorder=3, marker="o" if lab[:6] != "Binary" else "x"); xl, txt = v, f"{v:g}"
    ax.text(xl*1.28, y, txt, fontsize=6.8, color=INK, va="center")
ax.axvline(1.58, color=BLUE, lw=0.6, ls=(0, (2, 2)), zorder=0)
ax.set_xscale("log", base=2); ax.set_xlim(0.8, 64); ax.set_xticks([1, 2, 4, 8, 16, 32]); ax.set_xticklabels(["1", "2", "4", "8", "16", "32"]); ax.minorticks_off()
ax.set_yticks([-i for i in range(len(ladder))]); ax.set_yticklabels([l[0] for l in ladder], fontsize=6.9, color=INK); ax.tick_params(axis="y", length=0)
ax.set_ylim(-len(ladder)+0.4, 0.6); ax.spines["left"].set_visible(False); ax.set_xlabel("Bits per weight", fontsize=6.9)
ax.set_title("(a) Precision has reached its limit", loc="left", fontsize=7.6)
ax = axes[1]
th = o["thresholds"]; cst = o["constant_latest"]; dec = f4["decade"]
rows = [("Process technology, next decade", (dec, cst[1]), BLUE, "1.5 to 3.3"),
        ("Precision, once (4.25 to 1.58 bits)", (1.0, 4.25/1.58), BLUE, "2.7 at most"),
        ("Both together", (dec, cst[1]*4.25/1.58), BLUE, "1.5 to 9"),
        ("Price record, one year", (13, 13), GREY, "13"),
        ("Needed to leave the band:\nagainst the mean qualifier", (15.8, 15.8), INK, "16"),
        ("against the high-scoring student", (30, 37.5), INK, "30 to 38")]
for i, (lab, (a, b), c, txt) in enumerate(rows):
    y = -i
    if abs(a-b) < 1e-9: ax.scatter([a], [y], s=30, color=c, zorder=3, edgecolor="white", linewidth=0.8)
    else: ax.plot([a, b], [y, y], color=c, lw=4.2, solid_capstyle="round")
    ax.text(b*1.22, y, txt, fontsize=6.8, color=INK, va="center")
ax.axvspan(100, 200, color=GREY, alpha=0.0)
ax.set_xscale("log"); ax.set_xlim(0.9, 110); ax.set_xticks([1, 3, 10, 30, 100]); ax.set_xticklabels(["1", "3", "10", "30", "100"]); ax.minorticks_off()
ax.set_yticks([-i for i in range(len(rows))]); ax.set_yticklabels([r[0] for r in rows], fontsize=6.9, color=INK, linespacing=1.15); ax.tick_params(axis="y", length=0)
ax.set_ylim(-len(rows)+0.4, 0.6); ax.spines["left"].set_visible(False); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_xlabel("Factor in energy per correct result", fontsize=6.9); ax.set_title("(b) What is left against what is needed", loc="left", fontsize=7.6)
save(fig, "fig_levers")
print("figures written")
