"""Figure for the future-work section (v24): design of the intrinsic test, and published energy ratios of a
brain-style (spiking) realization to an AI-style (non-spiking) realization of the same task."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
BLUE, GREY = "#2a78d6", "#a9a8a0"
INK, INK2, GRID, BAND = "#0b0b0b", "#52514e", "#e4e3dd", "#eef3fa"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False, "xtick.labelsize": 7, "ytick.labelsize": 7})
fig, axes = plt.subplots(2, 1, figsize=(7.0, 5.9), gridspec_kw=dict(hspace=0.2, height_ratios=[1.55, 1]))
# ---------------- (a) design: the biological circuit worked out in reverse
ax = axes[0]; ax.set_xlim(0, 10); ax.set_ylim(-0.25, 10); ax.axis("off")
def box(x, y, w, h, text, fc="white", ec=INK2, fs=6.9, col=INK, bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.18", fc=fc, ec=ec, lw=0.8))
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=fs, color=col, linespacing=1.25, fontweight="bold" if bold else "normal")
def arrow(x1, y1, x2, y2): ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=7, lw=0.7, color=INK2))
box(2.3, 8.75, 5.4, 1.1, "1  One simple task: CIFAR-10, near human accuracy", fc=BAND, ec=BLUE)
ax.text(0.15, 8.1, "the biological side, worked out in reverse", ha="left", va="center", fontsize=6.6, color=INK2)
ax.text(7.45, 8.1, "the machine side", ha="left", va="center", fontsize=6.6, color=INK2)
box(0.1, 6.0, 5.7, 1.55, "2  Take a published spiking circuit that reaches it;\nevery connection is one physical synapse")
box(0.1, 3.95, 5.7, 1.55, "3  Count what it uses per image: neurons kept at rest,\nspikes, synaptic events, time")
box(0.1, 1.9, 5.7, 1.55, "4  Price each with the budget entry of the biological\ncomponent: ATP per synaptic event, per spike, per neuron-second")
box(6.5, 4.6, 3.4, 2.95, "6  The same task in silicon:\nbinary-network chips, measured\nand simulated; a spiking chip,\nmeasured")
arrow(4.9, 8.75, 4.9, 7.57); arrow(7.2, 8.75, 7.2, 7.57); arrow(2.95, 6.0, 2.95, 5.52); arrow(2.95, 3.95, 2.95, 3.47)
box(0.1, 0.0, 9.8, 1.35, "Energy per correct classification, circuit against chip\nThis section: one simple task, as an anecdote and an estimate.     Future work: more complex tasks.", fc=BAND, ec=BLUE)
arrow(2.95, 1.9, 2.95, 1.37); arrow(9.55, 4.6, 9.55, 1.37)
box(6.5, 1.9, 2.7, 2.2, "5  Consistency check:\nthe same prices against\nthe measured power\nof cortex per neuron", fc="white", ec=GRID, fs=6.4, col=INK2)
ax.plot([5.82, 6.48], [2.7, 2.7], color=INK2, lw=0.6, ls=(0, (2, 2)))
ax.set_title("(a) The intrinsic comparison", loc="left", fontsize=7.8)
p = ax.get_position(); ax.set_position([-0.12, p.y0, 1.02, p.height])
# ---------------- (b) published ratios
ax = axes[1]
rows = [("Matched twins, low event-movement cost\n(Yan et al., CIFAR-10 and CIFAR-100)", (0.594, 0.872), BLUE, "0.59 to 0.87"),
        ("Matched twins, high event-movement cost\n(same study)", (1.316, 2.282), BLUE, "1.3 to 2.3"),
        ("Analytical metric, three datasets\n(Lemaire et al.)", (1/8, 1/6), BLUE, "0.13 to 0.17"),
        ("Different devices, one keyword spotter\n(Blouw et al.; not matched)", (0.27/29.8, 0.27/1.5), GREY, "0.009 to 0.18")]
ax.axvspan(0.1, 10, color=BAND, lw=0); ax.axvline(1, color=INK2, lw=0.7)
for i, (lab, (a, b), c, txt) in enumerate(rows):
    y = -i
    if abs(a - b) < 1e-9: ax.scatter([a], [y], s=30, color=c, zorder=3, edgecolor="white", linewidth=0.8)
    else: ax.plot([a, b], [y, y], color=c, lw=4.2, solid_capstyle="round", zorder=3)
    ax.text(4.0, y, txt, fontsize=6.9, color=INK, va="center", ha="left")
ax.set_xscale("log"); ax.set_xlim(0.005, 14); ax.set_xticks([0.01, 0.1, 1, 10]); ax.set_xticklabels(["0.01", "0.1", "1", "10"]); ax.minorticks_off()
ax.set_yticks([-i for i in range(len(rows))]); ax.set_yticklabels([r[0] for r in rows], fontsize=6.9, color=INK, linespacing=1.15); ax.tick_params(axis="y", length=0)
ax.spines["left"].set_visible(False); ax.set_ylim(-len(rows) + 0.35, 0.75)
ax.text(1.08, 0.5, "equal", fontsize=6.4, color=INK2, ha="left", va="center"); ax.text(1.08, -len(rows) + 0.5, "shaded: within one order of magnitude", fontsize=6.4, color=INK2, va="center")
ax.set_xlabel("Energy of the spiking realization / energy of the non-spiking one", fontsize=6.9)
ax.set_title("(b) What published comparisons of spiking and non-spiking silicon show", loc="left", fontsize=7.8)
fig.savefig("figs/fig_intrinsic.pdf", bbox_inches="tight"); fig.savefig("figs/fig_intrinsic.png", dpi=200, bbox_inches="tight")
N = dict(blouw_mJ=dict(cpu=6.3, gpu=29.8, jetson=5.6, movidius=1.5, loihi=0.27), blouw_ratio=[0.27/29.8, 0.27/1.5], blouw_adv=[1.5/0.27, 29.8/0.27],
         truenorth_mJ_per_frame_max=1000/6000, brain_J_per_s=20.0, organ_gap=20.0/(1/6000), davidson_breakeven=12/7, yan_c10_c100=[1.406, 1.635], yan_change=1.635/1.406)
json.dump(N, open("numbers_v24.json", "w"), indent=1); print(N)
