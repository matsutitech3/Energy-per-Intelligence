"""Figure for Section 7.2 (v22): the ordering part of the conjecture, step by step. All points are illustrations."""
import math, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, GREY = "#2a78d6", "#a9a8a0"
INK, INK2, GRID, BAND = "#0b0b0b", "#52514e", "#e4e3dd", "#eef3fa"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2, "ytick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False, "xtick.labelsize": 7, "ytick.labelsize": 7})
dev = {"A": (2, 3), "B": (5, 9), "C": (20, 28)}; new = {"D": (8, 10), "E": (0.5, 6)}
k = math.exp(sum(math.log(m/h) for h, m in dev.values())/len(dev))
N = dict(k=k, ratios={n: m/h for n, (h, m) in dev.items()}, forecast={n: k*h for n, (h, m) in new.items()}, off={n: max(m/(k*h), k*h/m) for n, (h, m) in new.items()},
         window={n: [k*h/3, k*h*3] for n, (h, m) in new.items()})
allp = {**dev, **new}; names = sorted(allp)
conc = sum(1 if (allp[a][0]-allp[b][0])*(allp[a][1]-allp[b][1]) > 0 else -1 for i, a in enumerate(names) for b in names[i+1:])
N["pairs"] = len(names)*(len(names)-1)//2; N["kendall_tau"] = conc/N["pairs"]
json.dump(N, open("numbers_v22.json", "w"), indent=1); print(N)
lo, hi = 0.25, 60
fig, axes = plt.subplots(1, 2, figsize=(7.0, 2.75), gridspec_kw=dict(wspace=0.38))
for ax in axes:
    ax.plot([lo, hi], [lo, hi], color=GREY, lw=0.7); ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(lo, hi); ax.set_ylim(lo, hi*2)
    ax.set_xticks([0.5, 2, 5, 20]); ax.set_xticklabels(["0.5", "2", "5", "20"]); ax.set_yticks([1, 3, 10, 30]); ax.set_yticklabels(["1", "3", "10", "30"]); ax.minorticks_off()
    ax.set_xlabel("Human, Wh per correct result", fontsize=7); ax.set_ylabel("Machine, Wh per correct result", fontsize=7)
ax = axes[0]
ax.plot([lo, hi], [k*lo, k*hi], color=BLUE, lw=1.2)
for n, (h, m) in dev.items():
    ax.scatter([h], [m], s=30, color=INK, zorder=3, edgecolor="white", linewidth=0.8); ax.text(h*1.18, m/1.12, f"{n}: {m/h:.1f} times", fontsize=6.8, va="top")
ax.text(0.3, 0.3*1.25, "equal cost", fontsize=6.3, color=INK2, rotation=40, va="bottom"); ax.text(1.0, k*1.0*1.45, f"machine = {k:.2f} x human", fontsize=6.8, color=BLUE, rotation=40, va="bottom", ha="center")
ax.set_title("(a) Steps 1 and 2: find the one exchange rate", loc="left", fontsize=7.8)
ax = axes[1]
ax.fill_between([lo, hi], [k*lo/3, k*hi/3], [k*lo*3, k*hi*3], color=BAND, lw=0); ax.plot([lo, hi], [k*lo, k*hi], color=BLUE, lw=1.2)
for n, (h, m) in new.items():
    f = k*h; ok = max(m/f, f/m) <= 3
    ax.plot([h, h], [f, m], color=INK2, lw=0.6, ls=(0, (2, 2))); ax.scatter([h], [f], s=30, facecolor="white", edgecolor=BLUE, linewidth=1.1, zorder=3)
    ax.scatter([h], [m], s=30, color=INK, zorder=4, edgecolor="white", linewidth=0.8)
    lab = f"{n}: forecast {f:.2g}, actual {m:g}\n" + ("within a factor of three" if ok else f"off by {max(m/f, f/m):.1f} times: an exception")
    if ok: ax.text(h*1.25, m/1.9, lab, fontsize=6.6, va="top", ha="left", linespacing=1.2)
    else: ax.text(h*0.62, m*2.4, lab, fontsize=6.6, va="bottom", ha="left", linespacing=1.2)
ax.text(22, k*22/2.6, "within a factor of three", fontsize=6.3, color=INK2, rotation=40, va="center", ha="center")
ax.set_title("(b) Steps 3 and 4: forecast new kinds from the human cost", loc="left", fontsize=7.8)
fig.savefig("figs/fig_ordering.pdf", bbox_inches="tight"); fig.savefig("figs/fig_ordering.png", dpi=200, bbox_inches="tight")
