"""Figure 8 (v20): energy of people alone, machines alone and the combination (each case to the cheaper solver) for the six-case
illustration of Section 7.5, at two boundaries. Equal human-energy weights, p = 1 for the two rows without a reported success rate,
no cost of dividing the work. Writes figs/fig_hybrid.* and merges its numbers into numbers_v16.json."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, GREY = "#2a78d6", "#a9a8a0"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3dd"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})
cases = ["AIME 2025/26, efficient configuration", "AIME 2022-24, lone stream", "SWE-bench Verified, lone agent", "SWE-bench Lite", "AIME 2024/25, frontier", "FrontierMath"]
tiers = {"S": [0.158, 4.16, 46.4, 2.1, 0.52, 1.07], "L": [0.011, 0.33, 3.91, 0.14, 0.035, 0.072]}
titles = {"S": "(a) Brain against accelerator", "L": "(b) Loaded human against loaded facility"}
N = {}
fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.25), gridspec_kw=dict(wspace=0.55))
for ax, k in zip(axes, ("S", "L")):
    v = tiers[k]; m = sum(v)/6; h = sum(min(x, 1) for x in v)/6; n_h = sum(1 for x in v if x > 1)
    N["fig_hybrid_" + k] = dict(people=1.0, machines=m, combined=h, to_people=[c for c, x in zip(cases, v) if x > 1])
    rows = [("People alone", 1.0, GREY, "1.00"), ("Machines alone", m, GREY, f"{m:.2f}"), ("Combined", h, BLUE, f"{h:.2f}  ({n_h} of 6 cases to the person)")]
    for i, (nm, x, c, lab) in enumerate(rows):
        ax.barh(-i, x, height=0.56, color=c, lw=0); ax.text(x + 0.012*max(1, m)*1.15, -i, lab, va="center", ha="left", fontsize=7.4, color=INK)
    ax.set_yticks([0, -1, -2]); ax.set_yticklabels([r[0] for r in rows], fontsize=7.6, color=INK); ax.tick_params(axis="y", length=0)
    G = min(1.0, m) - h; D = sum(abs(x - 1) for x in v)/6; N["fig_hybrid_" + k].update(budget=G, q_breakeven=G/D)
    ax.text(0, -2.95, f"Budget for dividing and misassigning the work: {G:.2f}\nBreak-even misassignment rate: {100*G/D:.1f}%" if G/D < 0.1 else f"Budget for dividing and misassigning the work: {G:.2f}\nBreak-even misassignment rate: {100*G/D:.0f}%", va="center", ha="left", fontsize=7.2, color=INK2, linespacing=1.35)
    ax.set_xlim(0, max(1, m)*1.18); ax.set_ylim(-3.45, 0.5); ax.spines["left"].set_visible(False)
    ax.axvline(0, color=INK2, lw=0.6); ax.set_title(titles[k], loc="left", fontsize=8.2, color=INK)
    ax.set_xlabel("Energy for the six cases, people alone = 1", fontsize=7.4)
fig.savefig("figs/fig_hybrid.pdf", bbox_inches="tight"); fig.savefig("figs/fig_hybrid.png", dpi=200, bbox_inches="tight")
json.dump(N, open("numbers_v20_fig.json", "w"), indent=1)
print({k: (round(v["machines"], 3), round(v["combined"], 3), v["to_people"]) for k, v in N.items() if k.startswith("fig_hybrid")})
