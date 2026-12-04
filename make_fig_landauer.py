"""Figure 11 (v31): (a) prices per elementary event, in joules per event, with the thermal energy as a scale only;
(b) energy per bit of CIFAR-10 label information, bounded on both sides, with evidence status on every row."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import label_information as S
BLUE, GREY = "#2a78d6", "#8d8c85"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3dd"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False, "xtick.labelsize": 7, "ytick.labelsize": 7})
fig, axes = plt.subplots(2, 1, figsize=(7.0, 4.5), gridspec_kw=dict(hspace=0.62, height_ratios=[1.0, 2.25]))
col = lambda side: BLUE if side == "bio" else GREY
# ---------------- (a) event prices
ax = axes[0]
names = ["One vesicle released (calculated budget entry)", "One bouton traversed by a spike (calculated budget entry)", "One 8-bit addition, 45 nm (published estimate)"]
for i, e in enumerate(S.events):
    ax.scatter([e["J"]], [-i], s=34, color=col(e["side"]), zorder=3, edgecolor="white", linewidth=0.8)
    v = e["J"] * 1e15; ax.text(e["J"] * 2.2, -i, (f"{v:.0f} fJ" if v >= 10 else f"{v:.1f} fJ") + " per event", fontsize=6.5, color=INK, va="center", ha="left")
ax.axvline(S.OUT["thermal_300"], color=INK, lw=0.9, ls=(0, (3, 2)))
ax.text(S.OUT["thermal_300"] * 1.8, -1.0, "thermal energy $k_BT\\ln 2$, $2.9\\times10^{-21}$ J at 300 K:\nan energy scale, not a minimum for these events", fontsize=6.3, color=INK2, va="center", ha="left", linespacing=1.2)
ax.set_yticks([0, -1, -2]); ax.set_yticklabels(names, fontsize=6.9); ax.tick_params(axis="y", length=0); ax.set_ylim(-2.6, 0.6)
ax.set_xscale("log"); ax.set_xlim(1e-21, 1e-10); ax.set_xticks([1e-21, 1e-18, 1e-15, 1e-12]); ax.set_xticklabels(["$10^{-21}$", "$10^{-18}$", "$10^{-15}$", "$10^{-12}$"]); ax.minorticks_off()
ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True); ax.spines["left"].set_visible(False)
ax.set_xlabel("Energy per event (joules per event, log scale)", fontsize=6.9)
ax.set_title("(a) Prices of elementary events", loc="left", fontsize=7.8)
# ---------------- (b) label information, both bounds
ax = axes[1]
lab = ["Tissue-priced network, rodent prices (estimate; software score)", "Tissue-priced network, human prices (estimate; software score)", "Binary-network chip, 3.8 µJ per image, 86.1% (measured)",
       "Binary-network chip, 14.4 µJ per image, 86.1% (measured)", "Spiking chip, 83.4% (measured)", "Mixed-precision chip, 92.2% (measured, convolutions only)", "Person, 95.1%, measured time at 20 W (assumed)"]
for i, r in enumerate(S.ROWS):
    y = -i; ax.plot([r["lo"], r["hi"]], [y, y], color=col(r["side"]), lw=6.5, solid_capstyle="butt", zorder=3)
    u, unit = (1e6, "µJ") if r["hi"] < 1e-3 else (1, "J")
    f = (lambda v: f"{v:.1f}") if r["hi"] * u < 100 else (lambda v: f"{v:.0f}")
    t = f"{f(r['lo']*u)} to {f(r['hi']*u)} {unit} per bit"
    if "J_per_bit" in r:
        ax.plot([r["J_per_bit"]] * 2, [y - 0.33, y + 0.33], color=INK, lw=1.3, zorder=4); t += f"; direct estimate {r['J_per_bit']:.1f} J"
        ax.text(r["lo"] / 2.2, y, t, fontsize=6.5, color=INK, va="center", ha="right")
    else: ax.text(r["hi"] * 2.2, y, t, fontsize=6.5, color=INK, va="center", ha="left")
ax.set_yticks([-i for i in range(len(S.ROWS))]); ax.set_yticklabels(lab, fontsize=6.9); ax.tick_params(axis="y", length=0); ax.set_ylim(-len(S.ROWS) + 0.4, 0.6)
ax.set_xscale("log"); ax.set_xlim(3e-7, 60); ax.set_xticks([1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10]); ax.set_xticklabels(["1 µJ", "10 µJ", "100 µJ", "1 mJ", "10 mJ", "100 mJ", "1 J", "10 J"]); ax.minorticks_off()
ax.grid(axis="x", color=GRID, lw=0.5); ax.set_axisbelow(True); ax.spines["left"].set_visible(False)
ax.set_xlabel("Energy per attempt divided by label information: from $e/\\log_2 10$ to $e/L(q)$ (joules per bit, log scale)", fontsize=6.9)
ax.set_title("(b) CIFAR-10: energy per bit of label information, bounded on both sides", loc="left", fontsize=7.8)
h = [plt.Line2D([], [], color=BLUE, lw=5, label="brain or tissue-priced"), plt.Line2D([], [], color=GREY, lw=5, label="silicon")]
ax.legend(handles=h, loc="upper right", fontsize=6.2, frameon=False, ncol=1, handlelength=1.4, borderaxespad=0.2)
fig.savefig("figs/fig_landauer.pdf", bbox_inches="tight"); fig.savefig("figs/fig_landauer.png", dpi=200, bbox_inches="tight"); print("ok")
