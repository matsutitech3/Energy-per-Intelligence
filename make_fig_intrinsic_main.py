"""Figure of Section 7 (v29): (a) energy per correct CIFAR-10 result against accuracy, with distinct symbols for
measurements, partial-boundary measurements, simulations and the tissue-priced circuit; (b) break-even occupancy."""
import numpy as np, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import intrinsic_estimate as E
BLUE, GREY = "#2a78d6", "#8d8c85"
INK, INK2, GRID, BAND = "#0b0b0b", "#52514e", "#e4e3dd", "#eef3fa"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False, "xtick.labelsize": 7, "ytick.labelsize": 7})
N = E.N
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.45), gridspec_kw=dict(wspace=0.32, width_ratios=[1.12, 1]))
# ---------------- (a) energy against accuracy
ax = axes[0]
for th in (90, 93):
    ax.axvline(th, color=INK2, lw=0.6, ls=(0, (2, 2))); ax.text(th - 0.15, 1.15, f"{th}% floor", fontsize=6.2, color=INK2, ha="right", va="bottom", rotation=90)
lab = {"Bankman et al., 28 nm": ("4.4", 0.35, 0), "BinarEye, 28 nm": ("16.7", 0.35, 0), "Knag et al., 10 nm": ("6.0", 0.35, 0), "TrueNorth, spiking": ("196, spiking chip", 0.35, 0),
       "ChewBaccaNN, 22 nm": ("1.5", 0.35, 0), "ChewBaccaNN, 22 nm, larger network": ("8.0", -0.35, 0), "Marsellus, 22 nm, 0.5 V": ("13", -0.35, 0), "Marsellus, 22 nm, 0.65 V": ("22", -0.35, 0)}
style = {"measured": dict(marker="o", s=30, color=GREY, edgecolor="white", linewidth=0.7), "as listed": dict(marker="o", s=26, facecolor="white", edgecolor=GREY, linewidth=1.1),
         "simulated": dict(marker="s", s=26, facecolor="white", edgecolor=GREY, linewidth=1.1), "measured, partial boundary": dict(marker="D", s=24, color=GREY, edgecolor="white", linewidth=0.7)}
for n_, e, a, s in N["chips_per_correct"]:
    ax.scatter([100*a], [e], zorder=3, **style[s]); t, dx, _ = lab[n_]
    ax.text(100*a + dx, e, t, fontsize=6.3, color=INK, va="center", ha="left" if dx > 0 else "right")
x0 = 100 * N["base_rodent"]["q"]
ax.plot([x0, x0], [N["low"]["uJ"], N["high"]["uJ"]], color=BLUE, lw=3.6, solid_capstyle="round", zorder=3, alpha=0.55)
for b, t in ((N["base_rodent"], "10, rodent prices"), (N["base_human"], "28, human prices")):
    ax.scatter([x0], [b["uJ"]], s=26, facecolor="white", edgecolor=BLUE, linewidth=1.2, zorder=4); ax.text(x0 + 0.35, b["uJ"], t, fontsize=6.3, color=INK, va="center")
ax.text(x0 + 0.35, N["high"]["uJ"], "310", fontsize=6.3, color=INK, va="center"); ax.text(x0 + 0.35, N["low"]["uJ"]*0.86, "7.5", fontsize=6.3, color=INK, va="center")
ax.annotate("", xy=(88.6, 75), xytext=(x0 - 0.25, 75), arrowprops=dict(arrowstyle="-|>", lw=0.7, color=BLUE, ls=(0, (2, 2))))
ax.text(90.9, 100, "score under joint tissue\nconstraints: unmeasured", fontsize=6.0, color=BLUE, ha="center", va="bottom", linespacing=1.15)
ax.set_yscale("log"); ax.set_ylim(1, 4000); ax.set_xlim(82.2, 97.6); ax.set_xticks([84, 86, 88, 90, 92, 94, 96])
ax.set_yticks([1, 10, 100, 1000]); ax.set_yticklabels(["1 µJ", "10 µJ", "100 µJ", "1 mJ"]); ax.minorticks_off(); ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_xlabel("CIFAR-10 accuracy of the configuration (%)", fontsize=6.9); ax.set_ylabel("Energy per correct result (log scale)", fontsize=6.9)
h = [plt.Line2D([], [], ls="", marker="o", ms=5, color=GREY, label="chip, measured"), plt.Line2D([], [], ls="", marker="D", ms=4.4, color=GREY, label="chip, measured, convolutions only"),
     plt.Line2D([], [], ls="", marker="o", ms=5, mfc="white", mec=GREY, mew=1.1, label="chip, as listed elsewhere"), plt.Line2D([], [], ls="", marker="s", ms=4.6, mfc="white", mec=GREY, mew=1.1, label="design, simulated"),
     plt.Line2D([], [], ls="", marker="o", ms=5, mfc="white", mec=BLUE, mew=1.2, label="tissue-priced circuit, estimate")]
ax.legend(handles=h, loc="upper left", fontsize=5.9, frameon=False, handletextpad=0.3, labelspacing=0.35, borderaxespad=0.1)
ax.set_title("(a) No measured chip clears a 90% floor at full boundary", loc="left", fontsize=7.6)
# ---------------- (b) break-even occupancy
ax = axes[1]
T = np.logspace(np.log10(0.02), np.log10(3.0), 200)
for key, ls, name in (("rodent", "-", "rodent prices"), ("human", (0, (4, 2)), "human prices")):
    a, b = N["line"][key]; y = (a + b * T) / N["base_rodent"]["q"]; ax.plot(T, y, color=BLUE, lw=1.5, ls=ls, zorder=3)
    ax.text(2.2, (a + b * 2.2) / N["base_rodent"]["q"] * (0.62 if key == "rodent" else 1.45), name, fontsize=6.3, color=BLUE, ha="right", va="center")
for n_, txt in (("Bankman et al., 28 nm", "4.4 µJ, 86.1%"), ("Marsellus, 22 nm, 0.5 V", "13 µJ, 92.2%, conv. only"), ("BinarEye, 28 nm", "16.7 µJ, 86.1%")):
    e = N["breakeven"][n_]["per_correct"]; ax.axhline(e, color=GREY, lw=0.8, zorder=1)
    ax.text(2.85, e * (1.17 if "Binar" in n_ else 0.85 if "Marsellus" in n_ else 1.17), txt, fontsize=6.0, color=INK2, ha="right", va="center")
be = N["breakeven"]["BinarEye, 28 nm"]
for t_, name, dy in ((be["human_s"], f"{1000*be['human_s']:.0f} ms", 1.9), (be["rodent_s"], f"{1000*be['rodent_s']:.0f} ms", 0.55)):
    ax.scatter([t_], [be["per_correct"]], s=22, color=INK, zorder=5); ax.text(t_, be["per_correct"] * dy, name, fontsize=6.3, color=INK, ha="center", va="center")
tb = N["cifar10h"]["le10s"]["mean_s"]
for t_, name in ((N["t0"], "150 ms\n(assumed)"), (tb, f"{tb:.1f} s decision\n(CIFAR-10H)")):
    ax.axvline(t_, color=INK2, lw=0.6, ls=(0, (2, 2))); ax.text(t_ * 0.93, 1.15, name, fontsize=6.0, color=INK2, ha="right", va="bottom", linespacing=1.1)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(0.02, 3.0); ax.set_ylim(1, 1000)
ax.set_xticks([0.03, 0.1, 0.3, 1, 3]); ax.set_xticklabels(["30 ms", "100 ms", "300 ms", "1 s", "3 s"]); ax.set_yticks([1, 10, 100, 1000]); ax.set_yticklabels(["1 µJ", "10 µJ", "100 µJ", "1 mJ"]); ax.minorticks_off()
ax.grid(axis="y", color=GRID, lw=0.5); ax.set_axisbelow(True)
ax.set_xlabel("Time for which the circuit is kept available per image (log scale)", fontsize=6.9)
ax.set_title("(b) The price list decides the side at 150 ms", loc="left", fontsize=7.6)
fig.savefig("figs/fig_intrinsic_main.pdf", bbox_inches="tight"); fig.savefig("figs/fig_intrinsic_main.png", dpi=200, bbox_inches="tight"); print("ok")
