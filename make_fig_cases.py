"""Figure 7 of v13: what can be inferred about energy per correct result in seven named cases (tier S), and the same-row accounting
effect between the brain/accelerator and loaded/loaded boundaries. Writes figs/fig_cases.* and numbers_v13.json."""
import math, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
BLUE, GREY = "#2a78d6", "#a9a8a0"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3dd"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6, "xtick.color": INK2,
    "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42, "axes.spines.top": False, "axes.spines.right": False})
# name, S, O, L, kind (m = measured GPU energy, n = measured node, GPU share; s = source-modelled; t = token conversion), open-ended, range
groups = [("Yang & Armour: measured GPU energy, score reported",
           [("AIME 2025/26, gpt-oss-120b", 0.158, 0.043, 0.011, "m", 0, None, 14.85, "0.158, cheapest eligible"), ("AIME 2025/26, GLM-4.7", 5.25, 1.42, 0.354, "m", 0, None, 14.85, "5.25, costliest eligible")]),
          ("Luo et al.: measured energy, success rate $p$ not reported (ticks: $p$ = 0.5, 0.25)",
           [("AIME 2022-24, lone stream", 4.16, 1.47, 0.333, "m", 1, None, 12.48, ""), ("SWE-bench Verified, lone agent", 46.4, 17.3, 3.91, "m", 1, None, 11.85, "")]),
          ("Modelled or converted from tokens, score reported",
           [("SWE-bench Lite, source's model", 2.1, 0.63, 0.14, "s", 0, None, 14.85, "2.1"), ("AIME 2024/25, tokens at 3 J", 0.52, 0.14, 0.035, "t", 0, None, 14.85, "0.52"),
            ("FrontierMath, latency at 3 J", 1.07, 0.29, 0.072, "t", 0, (0.43, 1.7), 14.85, "1.07 (0.43 to 1.7)")])]
rows = [r[:7] for g in groups for r in g[1]]
gm = lambda v: math.exp(sum(map(math.log, v))/len(v))
N = {}
for k, name in ((1, "S"), (2, "O"), (3, "L")):
    allv = [r[k] for r in rows]; sc = [r[k] for r in rows if not r[5]]; met = [r[k] for r in rows if r[4] == "m"]; ends = [rows[0][k], rows[1][k]]
    N[name] = dict(scored_min=min(sc), scored_max=max(sc), scored_fold=max(sc)/min(sc), gm_all_p1=gm(allv), gm_metered_p1=gm(met), gm_scored=gm(sc), gm_endpoints=gm(ends), arith_all_p1=sum(allv)/len(allv))
N["open"] = dict(aime_lone=4.16, swe_lone=46.4, p_cut_aime=4.16/100, p_cut_swe=46.4/100, swe_at_quarter=46.4/0.25, contrast=46.4/4.16)
N["boundary"] = dict(fleet=25.45/(0.24/0.14), lone_aime=25.45/2.040, lone_swe=25.45/2.147)
N["service"] = dict(tie_perfect=4/1.5, tie_12=5/1.5, tie_cohort=(60/6.3025)/1.5)
N["marginal"] = dict(human_Wh=[1*3/15, 1*3/12], f_m=[0.2/1.5, 0.25/1.5])
N["gemini"] = dict(per_attempt=1.75/5*3.7, per_correct=1.75/5*3.7*0.396/0.9813)
N["supply"] = dict(mw_loaded_humans=1e6/509)
N["toy"] = dict(gm_reverse=math.sqrt((10/1)*(1/10)), ratio_shift=200/1)
json.dump(N, open("numbers_v13.json", "w"), indent=1)
fig, (ax, bx) = plt.subplots(1, 2, figsize=(7.2, 3.6), gridspec_kw=dict(width_ratios=[4.2, 1.0], wspace=0.05))
X0 = 2e-8; y = 0; ys = []
ax.axvspan(0.01, 100, color=GRID, alpha=0.5, lw=0, zorder=0)
for gname, items in groups:
    ax.text(X0, y, gname, fontsize=7.4, fontweight="bold", va="center", color=INK); y -= 0.9
    for nm, s_, o_, l_, kind, op, rng, bf, lab in items:
        ax.text(X0, y, nm, fontsize=7.2, va="center", color=INK)
        face = BLUE if kind == "m" else "white"; mk = "s" if kind == "s" else "o"
        if rng: ax.plot(rng, [y, y], color=BLUE, lw=1.2, zorder=2)
        if op:
            ax.annotate("", xy=(s_*14, y), xytext=(s_, y), arrowprops=dict(arrowstyle="->", color=BLUE, lw=1.2))
            for pp in (0.5, 0.25): ax.plot([s_/pp]*2, [y-0.16, y+0.16], color=BLUE, lw=0.9)
            ax.text(s_/1.35, y, f"{s_:g}/p", fontsize=7, ha="right", va="center", color=INK)
        else:
            ax.text((rng[1] if rng else s_)*1.75, y, lab, fontsize=7, ha="left", va="center", color=INK)
        ax.scatter([s_], [y], s=34, marker=mk, facecolors=face, edgecolors=BLUE, linewidths=1.2, zorder=4)
        ys.append((y, bf)); y -= 0.9
    y -= 0.25
ybot = y + 0.5
ax.plot([1, 1], [ybot, 0.45], color=INK2, lw=0.8, zorder=1)
ax.text(0.8, ybot-0.05, "model uses less", fontsize=6.8, color=INK2, ha="right", va="top"); ax.text(1.25, ybot-0.05, "model uses more", fontsize=6.8, color=INK2, ha="left", va="top")
ax.set_yticks([]); ax.set_xscale("log"); ax.set_xlim(1.6e-8, 2.5e4); ax.set_ylim(ybot-0.55, 0.75); ax.spines["left"].set_visible(False)
ax.set_xticks([0.01, 0.1, 1, 10, 100, 1000]); ax.set_xticklabels(["0.01", "0.1", "1", "10", "100", "1,000"]); ax.spines["bottom"].set_bounds(0.01, 2.5e4); ax.minorticks_off()
ax.set_xlabel("$\\Psi_S$: model ÷ human energy per correct result", x=0.72, fontsize=7.4)
ax.set_title("(a) What each case supports at one boundary", loc="left", fontsize=8.2, color=INK)
for yy, f in ys:
    bx.plot([0, f], [yy, yy], color=GREY, lw=2.2, solid_capstyle="butt"); bx.text(f+0.6, yy, f"{f:.3g}", fontsize=7, va="center", ha="left", color=INK)
bx.set_yticks([]); bx.set_xlim(0, 22); bx.set_ylim(ybot-0.55, 0.75); bx.spines["left"].set_visible(False); bx.set_xticks([0, 10, 20])
bx.set_xlabel("$\\Psi_S/\\Psi_L$, same row", fontsize=7.4); bx.set_title("(b) Accounting alone", loc="left", fontsize=8.2, color=INK)
fig.savefig("figs/fig_cases.pdf", bbox_inches="tight"); fig.savefig("figs/fig_cases.png", dpi=120, bbox_inches="tight"); plt.close(fig)
for k, v in N.items(): print(k, {a: ([round(x, 4) for x in b] if isinstance(b, list) else round(b, 4)) for a, b in v.items()})
