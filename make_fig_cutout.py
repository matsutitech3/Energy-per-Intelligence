"""Appendix H figure (v29; formerly Figure 8): energy per correct CIFAR-10 classification at each boundary, and the sensitivities of the circuit estimate."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import intrinsic_estimate as E
BLUE, GREY = "#2a78d6", "#a9a8a0"
INK, INK2, GRID, BAND = "#0b0b0b", "#52514e", "#e4e3dd", "#eef3fa"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False, "xtick.labelsize": 7, "ytick.labelsize": 7})
N = E.N; HA, CA = 0.9391, 0.9327
fig, axes = plt.subplots(2, 1, figsize=(7.0, 7.4), gridspec_kw=dict(hspace=0.36, height_ratios=[1.0, 1.15]))
ax = axes[0]
pc = N["chips_per_correct"]
sim = [e for n, e, a, s in pc if s == "simulated"]
H = N["cifar10h"]; JB = H["le10s"]["J_per_correct"]; pcd = {n_: e for n_, e, a, st in pc}
rows = [("Whole brain at the measured decision time (20 W assumed)", (JB,)*2, BLUE, "38 J", [], True),
        ("Whole brain, 150 ms of occupancy (hypothetical): per image", (3.0,)*2, BLUE, "3 J per image; no score at this exposure", [], False),
        ("Published network at tissue rates per neuron, 150 ms", (N["topdown_uJ"][0]*1e-6/CA, N["topdown_uJ"][2]*1e-6/CA), BLUE, "12 to 42 µJ", [], True),
        ("Published network, priced by component: selected scenarios", (N["low"]["uJ"]*1e-6, N["high"]["uJ"]*1e-6), BLUE, "7.5 to 310 µJ; bases 10 (rodent), 28 (human)", [N["base_rodent"]["uJ"]*1e-6, N["base_human"]["uJ"]*1e-6], True),
        ("Spiking chip, measured, 83.4%", (N["truenorth_pc"]*1e-6,)*2, GREY, "196 µJ", [], True),
        ("Binary-network chips, measured, 86.1%", (pcd["Bankman et al., 28 nm"]*1e-6, pcd["BinarEye, 28 nm"]*1e-6), GREY, "4.4 to 17 µJ", [], True),
        ("Mixed-precision chip, measured, convolutions only, 92.2%", (pcd["Marsellus, 22 nm, 0.5 V"]*1e-6, pcd["Marsellus, 22 nm, 0.65 V"]*1e-6), GREY, "13 to 22 µJ", [], True),
        ("Binary-network design, simulated, 86.8 and 91.5%", (min(sim)*1e-6, max(sim)*1e-6), GREY, "1.5 to 8.0 µJ", [], True),
        ("The network's deliveries as 8-bit additions, 45 nm: per image", (N["silicon_adds_uJ"]*1e-6,)*2, GREY, "1.9 µJ: additions only", [], False)]
ys = []
for i, (lab, (a, b), c, txt, marks, per_correct) in enumerate(rows):
    y = -i - (0.5 if i >= 4 else 0) - (0.5 if i >= 8 else 0); ys.append(y)
    if abs(a - b) < 1e-15 and not per_correct: ax.scatter([a], [y], s=30, facecolor="white", zorder=3, edgecolor=c, linewidth=1.2)
    elif abs(a - b) < 1e-15: ax.scatter([a], [y], s=34, color=c, zorder=3, edgecolor="white", linewidth=0.8)
    else: ax.plot([a, b], [y, y], color=c, lw=4.6, solid_capstyle="round", zorder=3)
    for m in marks: ax.scatter([m], [y], s=24, color="white", zorder=4, edgecolor=INK, linewidth=0.9)
    ax.text(max(a, b)*2.3, y, txt, fontsize=6.8, color=INK, va="center", ha="left")
ax.set_xscale("log"); ax.set_xlim(3e-7, 6e3)
ax.set_xticks([1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10]); ax.set_xticklabels(["1 µJ", "10 µJ", "100 µJ", "1 mJ", "10 mJ", "100 mJ", "1 J", "10 J"]); ax.minorticks_off()
ax.set_yticks(ys); ax.set_yticklabels([r[0] for r in rows], fontsize=6.8, color=INK); ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False); ax.set_ylim(ys[-1] - 0.7, 0.7); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.axhline(-3.75, color=INK2, lw=0.5); ax.axhline(-8.25, color=INK2, lw=0.5, ls=(0, (2, 2)))
ax.text(4e3, 0.45, "person", fontsize=6.6, color=INK2, ha="right", va="center"); ax.text(4e3, -4.05, "machine", fontsize=6.6, color=INK2, ha="right", va="center"); ax.text(4e3, -8.55, "partial operation cost", fontsize=6.6, color=INK2, ha="right", va="center")
ax.set_xlabel("Energy per correct CIFAR-10 classification; open markers are per image (log scale)", fontsize=6.9)
ax.set_title("(a) One simple task at four boundaries on the human side and four on the machine side", loc="left", fontsize=7.8)
# ---- (b) sensitivities
ax = axes[1]
S = [(a, lo, hi) for a, lo, hi in N["sens"]]
labels = {"Two glial cells per neuron; 30 ATP per glucose": "Two glial cells per neuron, or 30 ATP per glucose"}
ax.axvline(1.0, color=INK2, lw=0.7)
for i, (lab, lo, hi) in enumerate(S):
    y = -i
    if abs(hi - lo) < 0.02: ax.scatter([hi], [y], s=30, color=BLUE, zorder=3, edgecolor="white", linewidth=0.8)
    else: ax.plot([lo, hi], [y, y], color=BLUE, lw=4.6, solid_capstyle="round", zorder=3)
    t = f"{hi:.2f}" if abs(hi - lo) < 0.02 else f"{lo:.2f} to {hi:.2f}"
    ax.text(max(lo, hi)*1.07, y, "× " + t, fontsize=6.8, color=INK, va="center", ha="left")
ax.set_xscale("log"); ax.set_xlim(0.7, 8.5); ax.set_xticks([1, 2, 3, 5]); ax.set_xticklabels(["1", "2", "3", "5"]); ax.minorticks_off()
ax.set_yticks([-i for i in range(len(S))]); ax.set_yticklabels([labels.get(a, a) for a, _, _ in S], fontsize=6.8, color=INK); ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False); ax.set_ylim(-len(S) + 0.3, 0.7); ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_xlabel("Factor on the rodent-priced base of 10 µJ per correct classification, each change alone (log scale)", fontsize=6.9)
ax.set_title("(b) What moves the circuit estimate", loc="left", fontsize=7.8)
fig.savefig("figs/fig_cutout.pdf", bbox_inches="tight"); fig.savefig("figs/fig_cutout.png", dpi=200, bbox_inches="tight")
print("ok")
