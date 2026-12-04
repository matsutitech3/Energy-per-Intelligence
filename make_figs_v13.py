import math, json
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
BLUE, ORANGE, AQUA, GREY = "#2a78d6", "#eb6834", "#1baf7a", "#a9a8a0"
INK, INK2, GRID = "#0b0b0b", "#52514e", "#e4e3dd"
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans", "axes.edgecolor": INK2, "axes.linewidth": 0.6,
    "xtick.color": INK2, "ytick.color": INK, "text.color": INK, "axes.labelcolor": INK2, "pdf.fonttype": 42,
    "axes.spines.top": False, "axes.spines.right": False})
N = {}
# ---------------- human tiers ----------------
S, O, L = 20.0, 115.0, 509.0
tee = 2400*4184/86400
N["human"] = dict(tee_W=tee, L_2000=tee*8760/2000, L_1500=tee*8760/1500, L_2500=tee*8760/2500, MET_W=70*4184/3600,
                  desk_lo=1.3*70*4184/3600, desk_hi=1.5*70*4184/3600, dev_W=20*365.25*24*100/80000)
# ---------------- machine conversion (Elsworth Table 1, comprehensive) ----------------
acc, host, idle, ovh = 0.14, 0.06, 0.02, 0.02; tot = 0.24
fS = acc/tot; fO = (acc+host)*(tot/(tot-ovh))/tot; fL = 1.0
eL = 3.0; eO = eL*fO; eS = eL*fS
N["conv"] = dict(fS=fS, fO=fO, eS=eS, eO=eO, eL=eL, fac_over_acc=tot/acc, kr_star=[(S/4)/eS, (O/4)/eO, (L/4)/eL],
                 tok_per_h=[S*3600/eS, O*3600/eO, L*3600/eL], oviedo=[0.31*3600/300, 0.16*3600/300, 0.60*3600/300, 4.32*3600/5000], ruf=2.4322*3.6)
# ---------------- Eq.2 counterexample ----------------
e = [1, 3]; p = [1, .25]; Nn = [1, 1]
exact = sum(ei/pi for ei, pi in zip(e, p)); old = (sum(e)/sum(Nn))*sum(n/pi for n, pi in zip(Nn, p))
new = (sum(ei/pi for ei, pi in zip(e, p))/sum(n/pi for n, pi in zip(Nn, p)))*sum(n/pi for n, pi in zip(Nn, p))
N["eq2"] = dict(exact=exact, old=old, new=new)
# ---------------- decode model, DGX B200 ----------------
P, BW, CAP = 14.3e3, 64e12, 1440e9
Ws, We, a, KVB = 17e9, 654e9, 20/654, 61*(512+64)*2
def W(B): return Ws + We*(1-(1-a)**B)
def etok(B, ctx): return P*(W(B)+B*ctx*KVB)/BW/B
def bmax(ctx): return int((CAP-(Ws+We))/(ctx*KVB))
dec = {}
for ctx in (8000, 32000, 128000):
    bm = bmax(ctx)
    dec[ctx] = dict(bmax=bm, e1=etok(1, ctx), emax=etok(bm, ctx), gain=etok(1, ctx)/etok(bm, ctx), floor=P*ctx*KVB/BW,
                    rate=BW/(W(bm)+bm*ctx*KVB), agg=bm*BW/(W(bm)+bm*ctx*KVB))
N["decode"] = dec; N["kvb"] = KVB
att = 2*128*61*(576+512)
N["flop_check"] = {c: dict(agg=dec[c]["agg"], w_pf=dec[c]["agg"]*74e9/1e15, att_per_tok=att*c, tot_pf=dec[c]["agg"]*(74e9+att*c)/1e15, frac36=dec[c]["agg"]*(74e9+att*c)/36e15) for c in dec}
# ---------------- scenarios ----------------
def H(T, q=1.0, n=1.0): return [x*T*n/q for x in (S, O, L)]          # human J per accepted result
sc = {}
# measured GPU energy per correct AIME answer (Yang & Armour), AIME 2025/26, human mean 6.3/15 in 3 h
hA = [x*3*3600/6.3025 for x in (S, O, L)]
N["aime_h_Wh"] = [h/3600 for h in hA]
for nm, wh in (("AIME 25/26, gpt-oss-120b (medium), RTX PRO 6000", 1.5), ("AIME 25/26, GLM-4.7 (thinking), 8xH100", 50.0)):
    Ea = wh*3600; sc[nm] = [Ea/hA[0], Ea*(fO/fS)/hA[1], Ea*(1/fS)/hA[2]]
# Luo lone stream AIME 2022-24, Qwen3.8-27B: p*Psi
q_a = 4.8733/15
sc["AIME 22-24, Qwen3.8-27B lone stream"] = [313.2e3*(17531/29802)/H(720, q_a)[0], 313.2e3*1.2/H(720, q_a)[1], 313.2e3*1.2/H(720, q_a)[2]]
N["luo_aime_gpu_frac"] = 17531/29802
# Luo lone agent SWE-bench Verified: p*Psi
sc["SWE-bench Verified, Qwen3.8-27B lone agent"] = [2989e3*0.559/H(1800)[0], 2989e3*1.2/H(1800)[1], 2989e3*1.2/H(1800)[2]]
N["luo"] = dict(minutes=2989e3/1406/60, tokens=2989e3/58.383, cepS=2989e3*0.559/1800, cepOL=2989e3*1.2/1800, same_chat=2955/920, agent_chat=58383/920,
                cf_kJ=2989e3/58.383*0.920/1e3, cf_kJ_pue=2989e3/58.383*0.920*1.2/1e3, cf_cepOL=2989e3/58.383*0.920*1.2/1800, narr=1494/4)
# Ruf modeled
Er = 0.029204*3.6e6/0.8125
sc["SWE-bench Lite, GPT-5.3-codex (modeled)"] = [Er*fS/H(1800)[0], Er/H(1800)[1], Er/H(1800)[2]]
N["ruf"] = dict(kWh_res=0.029204/0.8125, kJ_res=Er/1e3, cepS=Er*fS/1800, cepOL=Er/1800)
# AIME frontier, Vals (2024/25), human mean ~6.1
q_v = 5.935/15; Nv, pv = 10690, 0.9813
sc["AIME 24/25, Gemini 3.1 Pro (tokens x 3 J)"] = [Nv*eS/pv/H(720, q_v)[0], Nv*eO/pv/H(720, q_v)[1], Nv*eL/pv/H(720, q_v)[2]]
# FrontierMath
fm = 4.5*3600*4.5/(0.19*23); Nf, pf = 45000, 0.22
sc["FrontierMath, o4-mini vs. team yield"] = [Nf*eS/pf/(S*fm), Nf*eO/pf/(O*fm), Nf*eL/pf/(L*fm)]
N["fm"] = dict(person_h=fm/3600, L_lo=18000*eL/pf/(L*fm), L_hi=72000*eL/pf/(L*fm), S_lo=18000*eS/pf/(S*fm), S_hi=72000*eS/pf/(S*fm), O_lo=18000*eO/pf/(O*fm), O_hi=72000*eO/pf/(O*fm))
# ARC-AGI-2: a budget, not a ratio (third-round review). f = share of the bill that is generated output.
Na, pa, Ta = 0.254/10e-6, 0.942, 539.65
arc_ceiling = [Na*eS/pa/(S*Ta), Na*eO/pa/(O*Ta), Na*eL/pa/(L*Ta)]            # Psi at f = 1
arc_parity_tok = [pa*S*Ta/eS, pa*O*Ta/eO, pa*L*Ta/eL]                        # output tokens per attempt at parity
N["arc"] = dict(ceiling_tokens=Na, psi_at_f1=arc_ceiling, parity_tokens=arc_parity_tok, parity_f=[t/Na for t in arc_parity_tok],
                human_kJ=[x*Ta/1e3 for x in (S, O, L)], psi_S_f020=0.2*arc_ceiling[0],
                alt_seconds=dict(pair=409.46, task=539.65, two_sub=654.17), reweight_95=dict(task=[448, 655], two_sub=[530, 812]))
N["aime_v"] = dict(kappa=Nv/(4*720), rho=q_v/pv, hS=H(720,q_v)[0])
N["yang_low"] = [0.54*3600/hA[0]]
N["L_sens"] = {h: [v[2]*L/(tee*8760/h) for v in sc.values()] for h in (1500, 2500)}
N["scenarios"] = {k: [float(f"{x:.3g}") for x in v] for k, v in sc.items()}
# break-even J/token (accelerator at S; facility at O and L)
be = {}
for nm, (Nn_, p_, hh) in {"AIME 24/25": (Nv, pv, H(720, q_v)), "FrontierMath": (Nf, pf, [S*fm, O*fm, L*fm])}.items():
    be[nm] = [hh[0]*p_/Nn_, hh[1]*p_/Nn_, hh[2]*p_/Nn_]   # S: accel J/tok; O: facility-figure J/tok such that active share ties; L: facility J/tok
N["breakeven_J_per_tok"] = {k: [float(f"{x:.3g}") for x in v] for k, v in be.items()}
# budgets
N["budgets"] = dict(per_h=[S*3600/eS, O*3600/eO, L*3600/eL], imo=[x*9*3600/y for x, y in ((S, eS), (O, eO), (L, eL))], imo_cap=6*4*256000,
                    imo_cap_psi=[6*4*256000*y/(x*9*3600) for x, y in ((S, eS), (O, eO), (L, eL))],
                    gdpval=[x*404*60/y for x, y in ((S, eS), (O, eO), (L, eL))], arc3=[x*600/y for x, y in ((S, eS), (O, eO), (L, eL))],
                    session_h=[600*fS/S, 600*fO/O, 600/L])
N["games"] = dict(go=[40000/O, 40000/L], chess=[3/S, 3/O, 3/L])
N["tau"] = dict(beta=math.log(4)/math.log(8), ex=(1/0.27-1)**(1/(math.log(4)/math.log(8)))*12)
N["v4"] = dict(aime_g=[ (P_*3/6.3025)/50 for P_ in (509, 407, 679)], early_min=1.5*6.3025/20*60, swe_hours=[2989e3*0.559/20/3600, 2989e3*1.2/115/3600, 2989e3*1.2/509/3600], ruf_allow_Wh=115*0.5-0.029204/0.8125*1000, ruf_allow_frac=(115*0.5)/(0.029204/0.8125*1000)-1, ruf_allow_L=(509*0.5)/(0.029204/0.8125*1000)-1,
  fm_be=dict(S=[S*fm*pf/n for n in (72000, 45000, 18000)], L=[L*fm*pf/n for n in (72000, 45000, 18000)]), imo=dict(full=6*4*256000, one=6*256000, psi_one=[6*256000*y/(x*9*3600) for x, y in ((S, eS), (O, eO), (L, eL))], psi_full=[6*4*256000*y/(x*9*3600) for x, y in ((S, eS), (O, eO), (L, eL))]),
  lone_aime_p=[sc["AIME 22-24, Qwen3.8-27B lone stream"][2]*509/P_ for P_ in (509, 407, 679)], bfac=dict(fleet=(509/20)/(1/fS), fleetSO=(115/20)/(fO/fS), luo_code=(509/20)/(1.2/0.559), luo_aime=(509/20)/(1.2*29802/17531)), gd2=[2*x*404*60/y for x, y in ((S, eS), (O, eO), (L, eL))])


# ---------------- v7 additions ----------------
# AIME: per-score energies, crossover times, single-request break-even penalties, workload-indexed boundary factor
hS = 60.0/6.3025
N["aime7"] = dict(mean_Wh=hS, perfect_Wh=4.0, cross_min_mean=1.5/hS*180, cross_min_perfect=1.5/4.0*180, pen_mean=hS/1.5, pen_perfect=4.0/1.5,
                  single=[1.5*2.9, 1.5*6.6, 1.5*18.5], quart_II_2026=dict(n=673, mean=6.55, q1=3, med=6, q3=9, Wh=[60/9, 60/6, 60/3]),
                  quart_I_2026_referee=dict(n=4747, mean=6.26, q1=4, med=6, q3=9, Wh=[60/9, 60/6, 60/4]), student_weighted_2026=(4747*6.26+673*6.55)/(4747+673),
                  g_cross=(L*3/6.3025)/50, L_human_Wh=L*3/6.3025, bfac_exact=L/S)
N["lone_aime_pPsi"] = sc["AIME 22-24, Qwen3.8-27B lone stream"]; N["swe_pPsi"] = sc["SWE-bench Verified, Qwen3.8-27B lone agent"]
# decode: mixed-precision time fraction (FP8 weights at 36 PFLOP/s dense, BF16 attention at 18 PFLOP/s dense)
N["mixed"] = {c: dict(fp8=dec[c]["agg"]*74e9/1e15, bf16=dec[c]["agg"]*att*c/1e15, frac=dec[c]["agg"]*74e9/36e15+dec[c]["agg"]*att*c/18e15) for c in dec}
# training
Ed, Ec = 20*8760*100/1e6, 509*80000/1e6; dlt = Ed/Ec; kwh = 10.2/8*0.75*1.2
kap = 3.7; b_tok = (L*(1+dlt))/(4*kap)   # kappa rounded as printed in the paper
def thr(E_MWh):
    J = E_MWh*3.6e9; return dict(parity=J/(b_tok-eL), equal=J/eL, neutral=J/(dlt*eL))
ET = 2.1e6*kwh/1e3
tr = dict(Ed=Ed, Ec=Ec, delta=dlt, kwh=kwh, kappa=kap, b=b_tok, train_share_at_parity=(b_tok-eL)/b_tok,
          oss=dict(MWh=ET, load=[2.1e6*10.2/8*f*1.2/1e3 for f in (0.5, 0.75, 1.0)], gpu_only=2.1e6*0.7*0.75/1e3, thr=thr(ET), life=ET/(Ed+Ec), dev=ET/Ed),
          oss4=dict(MWh=4*ET, thr=thr(4*ET)), gpt3=dict(MWh=1287, thr=thr(1287), life=1287/(Ed+Ec), dev=1287/Ed),
          grok=dict(MWh=310000, thr=thr(310000), check=246e6*kwh/1e6), bloom=dict(dyn=433.196, idle=256.646, tot=689.842, thr=thr(689.842), dep_kWh=914, req=230768, Wh_req=914e3/230768),
          dsv3=dict(hours=2.788e6, MWh=2.788e6*kwh/1e3, load=[2.788e6*10.2/8*f*1.2/1e3 for f in (0.5, 0.75, 1.0)], pre=2664/2788, ctx=119/2788, post=5/2788, thr=thr(2.788e6*kwh/1e3)),
          kstar=dict(psi120=ET/(Ec*(1+dlt-1.20)), ratio120=1.20/(1+dlt), aime=ET/(Ec*(1+dlt-1.5*1.71/(L*3/6.3025)))),
          aime_answers=dict(mean=ET*1e6/((1+dlt)*L*3/6.3025-1.5*1.71), perfect=ET*1e6/((1+dlt)*L*3/15-1.5*1.71), L_ans=1.5*1.71, psiL=1.5*1.71/(L*3/6.3025)),
          flow={r: (1+r)/(1+dlt) for r in (0.5, 1.0, 2.0)})
N["train"] = tr

# ---------------- v9 additions (fourth-round review) ----------------
# AIME at a common score floor, robustness of the bracket, and a bound for the 2026 items
m25, m26 = (6.16+6.24)/2, (6.26+6.55)/2
N["aime9"] = dict(floor_Wh=[60/15, 60/12], low_ratio=[1.5/5, 1.5/4], high_ratio=[50/5, 50/4], min_mean_for_bracket=60/50,
                  power_range_W=[1.5*6.3025/3, 50*6.3025/3], Wh_at_16p3W=16.3*3/6.3025,
                  C_min=0.8*240, C26_min=0.8*240-120, bound_mult=192/72, bound_Wh=1.5*192/72, acc26_min=72/120,
                  cohort26_Wh=60/m26, mean26=m26, pooled_r_for_tie=(60/m26)/(192/72),
                  lone_GPU_Wh=313.2e3*(17531/29802)/3600, lone_cohort_Wh=60/4.873, lone_ratio_p1=313.2e3*(17531/29802)/3600/(60/4.873),
                  margin_L_fleet=[1/(50*(1/fS)/(L*3/6.3025)), 1/(1.5*(1/fS)/(L*3/6.3025))])
# ARC-AGI-2 with the organizer's price and fractional credit on both sides
Na9, pa9 = 0.2537497833333333/10e-6, 0.9416666666666667
arc9 = {}
for nm, Hc in (("all_pairs_ever", 539.65), ("all_pairs_first2", 654.17), ("fraction_ever", 468.10), ("fraction_first2", 559.36)):
    bud = [pa9*S*Hc/eS, pa9*O*Hc/eO, pa9*L*Hc/eL]
    arc9[nm] = dict(H=Hc, budget=bud, share=[b/Na9 for b in bud], proxy_f1=[Na9/b for b in bud])
N["arc9"] = dict(ceiling=Na9, p=pa9, policies=arc9, proxy_S_f015=[0.15*arc9["fraction_first2"]["proxy_f1"][0], 0.15*arc9["fraction_ever"]["proxy_f1"][0]])
# training in the measured unit (accepted AIME answers)
Mans = 1.5*(1/fS); Hans = L*3/6.3025; Tw = ET*1e6
N["train9"] = dict(M=Mans, H=Hans, Hd=Hans*(1+dlt), T_Wh=Tw, parity=Tw/(Hans*(1+dlt)-Mans), equal=Tw/Mans, neutral=Tw/(dlt*Mans),
                   share_at_parity=1-Mans/(Hans*(1+dlt)), r_eq=(Tw/Mans)/(Tw/(Hans*(1+dlt)-Mans)), r_neu=(Tw/(dlt*Mans))/(Tw/(Hans*(1+dlt)-Mans)),
                   parity_load=[2.1e6*10.2/8*f*1.2*1e3/(Hans*(1+dlt)-Mans) for f in (0.5, 1.0)], parity_perfect=Tw/((L*3/15)*(1+dlt)-Mans),
                   epoch_kW=0.7*2.03*1.2*0.75, epoch_GWh=246e6*0.7*2.03*1.2*0.75/1e6)
N["coding9"] = dict(node_kWh=2989/3600, fac_Wh=2989*1.2/3.6, body_h=2989e3*1.2/O/3600, body_h_p05=2989e3*1.2/O/3600/0.5, decode_min_40k=40000/44.5/60)
json.dump(N, open("numbers_v13_figs.json", "w"), indent=1, default=float)

# =====================================================================
# Figures (v7). Blue = human, grey = silicon. Filled = metered or reported; open = extrapolated, modeled or assumed.
def sci(v):
    e = int(math.floor(math.log10(v))); m = v/10**e
    return rf"${m:.1f}\times10^{{{e}}}$"
def dotrow(ax, labels, vals, cols, fmt, xlim, pad=1.25, markers=None, faces=None):
    y = np.arange(len(vals))[::-1]
    for i, (yi, v) in enumerate(zip(y, vals)):
        mk = markers[i] if markers else "o"; fc = faces[i] if faces else cols[i]
        ax.scatter([v], [yi], s=30, marker=mk, facecolors=fc, edgecolors=cols[i], zorder=3, linewidths=1.2)
        ax.text(v*pad, yi, fmt(v), va="center", ha="left", fontsize=7.5)
    ax.set_yticks(y); ax.set_yticklabels(labels); ax.set_xscale("log"); ax.set_xlim(*xlim)
    ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.set_ylim(-0.6, len(vals)-0.4)

# ---------- Figure 1: AIME (a) observed, (b) scenarios ----------
A7 = N["aime7"]; A9 = N["aime9"]
fig, (ax, bx) = plt.subplots(2, 1, figsize=(6.6, 4.5), gridspec_kw=dict(height_ratios=[3.3, 2.2], hspace=0.42), sharex=True)
Y2, Y1, Y0 = 2.3, 1.15, 0.0
ax.plot([1.5, 50], [Y2, Y2], color=GREY, lw=2.2, solid_capstyle="round", zorder=2); ax.scatter([1.5, 50], [Y2, Y2], s=32, color=GREY, zorder=3, linewidths=0)
ax.text(1.38, Y2+0.22, "minimum 1.5 Wh\ngpt-oss-120b, 1 GPU", ha="left", va="bottom", fontsize=6.8); ax.text(50, Y2+0.22, "maximum 50 Wh\nGLM-4.7, 8 GPUs", ha="center", va="bottom", fontsize=6.8)
ax.text(8.7, Y2+0.12, "span of 29 configurations (not a density)", ha="center", va="bottom", fontsize=6.4, color=INK2)
ax.plot(A9["floor_Wh"], [Y1, Y1], color=BLUE, lw=6, solid_capstyle="butt", zorder=3)
ax.text(5.6, Y1, "4 to 5 Wh", va="center", ha="left", fontsize=7.2, color=INK)
q3, med, q1 = A7["quart_II_2026"]["Wh"]
ax.plot([q3, q1], [Y0, Y0], color=BLUE, lw=5, solid_capstyle="butt", zorder=2, alpha=0.3)
ax.scatter([A7["mean_Wh"]], [Y0], s=36, color=BLUE, zorder=4, linewidths=0, marker="D")
ax.text(A7["mean_Wh"], Y0-0.26, "9.5 Wh", ha="center", va="top", fontsize=7.2, color=INK)
ax.text(q1*1.12, Y0, "quartile scores 9 and 3\non one form: 6.7 to 20 Wh", va="center", ha="left", fontsize=6.4, color=INK2)
ax.set_yticks([Y2, Y1, Y0]); ax.set_yticklabels(["GPU, saturated serving:\n29 configurations scoring\n80% or better (metered)", "Student brain,\nscoring 80 to 100%\n(12 to 15 correct)", "Student brain,\ncohort mean\n(6.30 correct)"])
ax.set_ylim(-0.75, 3.25); ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.grid(True, axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.set_title("(a) Measured machine energy and student energy at 20 W for the full three hours (assumed)", loc="left", fontsize=8.2, color=INK)
Z1, Z0 = 1.0, 0.0
lo, gm, hi = A7["single"]
bx.plot([lo, hi], [Z1, Z1], color=GREY, lw=1.4, ls=(0, (3, 2)), zorder=2); bx.scatter([gm], [Z1], s=30, facecolors="white", edgecolors=GREY, zorder=5, linewidths=1.3)
bx.plot([4.0, 5.0], [Z1, Z1], color=BLUE, lw=7, alpha=0.35, solid_capstyle="butt", zorder=3)
for v in (4.0, 5.0, A7["mean_Wh"]):
    bx.plot([v, v], [Z1-0.17, Z1+0.17], color=INK, lw=1.0, zorder=4)
bx.text(3.6, Z1+0.22, "ties the 12 to 15 band\nat $\\times$2.7 to $\\times$3.3", ha="center", va="bottom", fontsize=6.3, color=INK)
bx.text(A7["mean_Wh"]*1.12, Z1+0.22, "ties the cohort\nat $\\times$6.3", ha="center", va="bottom", fontsize=6.3, color=INK)
bx.text(gm*1.08, Z1-0.2, "scenario: $\\times$6.6", ha="left", va="top", fontsize=6.3, color=INK2)
bx.text(hi*1.12, Z1, "4.4 to 28 Wh", va="center", fontsize=6.8, color=INK2)
bx.annotate("", xy=(1.05, Z0), xytext=(A9["bound_Wh"], Z0), arrowprops=dict(arrowstyle="->", color=GREY, lw=1.3))
bx.plot([A9["bound_Wh"]]*2, [Z0-0.17, Z0+0.17], color=GREY, lw=1.6)
bx.text(2.0, Z0-0.2, "at most 4.0 Wh (bound)", va="top", ha="center", fontsize=6.8, color=INK2)
bx.scatter([A9["cohort26_Wh"]], [Z0], s=30, color=BLUE, marker="D", zorder=4, linewidths=0); bx.text(A9["cohort26_Wh"]*1.15, Z0, "2026 cohort, 9.4 Wh", va="center", ha="left", fontsize=6.8, color=INK2)
bx.set_yticks([Z1, Z0]); bx.set_yticklabels(["Cheapest configuration,\none request at a time\n(extrapolated, another node)", "Cheapest configuration,\n2026 items only\n(worst-case allocation)"])
bx.set_xscale("log"); bx.set_xlim(1, 100); bx.set_ylim(-0.7, 1.75); bx.tick_params(axis="y", length=0); bx.spines["left"].set_visible(False)
bx.set_xticks([1, 2, 5, 10, 20, 50, 100]); bx.set_xticklabels(["1", "2", "5", "10", "20", "50", "100"]); bx.minorticks_off()
bx.set_xlabel("Energy per correct AIME answer (Wh)"); bx.grid(True, axis="x", color=GRID, lw=0.6); bx.set_axisbelow(True)
bx.set_title("(b) Two sensitivities for the cheapest configuration (not measured)", loc="left", fontsize=8.2, color=INK)
fig.savefig("figs/fig_aime.pdf", bbox_inches="tight"); fig.savefig("figs/fig_aime.png", dpi=110, bbox_inches="tight"); plt.close(fig)

# ---------- Figure 2: devices ----------
fig = plt.figure(figsize=(6.6, 5.4)); gs = fig.add_gridspec(3, 1, height_ratios=[7, 3.3, 4.3], hspace=0.66)
ax = fig.add_subplot(gs[0, 0])
dotrow(ax, ["Neurons, human brain", "Synapses, human brain", "Transistors, one B200 GPU", "Memory bits, one B200 GPU (180 GB)",
            "Weight bits, 671B-parameter model, FP8", "Transistors, 72-GPU rack", "Memory bits, 72-GPU rack (13.5 TB)"],
       [8.6e10, 5e14, 2.08e11, 1.44e12, 5.368e12, 1.4976e13, 1.08e14], [BLUE, BLUE]+[GREY]*5, sci, (1e10, 1e16))
ax.set_title("(a) Device counts", loc="left", fontsize=8.5, color=INK)
ax = fig.add_subplot(gs[1, 0])
ax.set_axis_off(); ax.set_xlim(0, 1); ax.set_ylim(-0.6, 2.6)
for yi, (nm, val, unit, c) in zip([2, 1, 0], [("Synapse (cortex, 0.7 Hz mean rate)", "0.7", "synaptic events per second", BLUE),
        ("Stored bit, B200 (8 TB/s over 180 GB)", "44", "full-memory read sweeps per second", GREY), ("Transistor, B200 (4.5 PFLOP/s over 208 B)", "21,600", "peak FP8 operations per second", GREY)]):
    ax.scatter([0.012], [yi], s=28, color=c, linewidths=0); ax.text(0.03, yi, nm, va="center", fontsize=8)
    ax.text(0.60, yi, val, va="center", ha="right", fontsize=8.5, fontweight="bold"); ax.text(0.62, yi, unit, va="center", fontsize=8, color=INK2)
ax.set_title("(b) Throughput per device: three quantities in three different units, with no common axis", loc="left", fontsize=8.5, color=INK)
ax = fig.add_subplot(gs[2, 0])
dotrow(ax, ["One human brain (one serial stream)", "27B model, 2 GPUs: requests decoding concurrently (observed)", "671B model, 8 GPUs, 128k context (modeled capacity limit)",
            "671B model, 8 GPUs, 8k context (modeled capacity limit)"],
       [1, 20, dec[128000]["bmax"], dec[8000]["bmax"]], [BLUE, GREY, GREY, GREY], lambda v: f"{v:,.0f}", (0.7, 1e4), pad=1.2,
       markers=["o", "o", "D", "D"], faces=[BLUE, GREY, "white", "white"])
ax.set_title("(c) Streams served by one stored set of weights", loc="left", fontsize=8.5, color=INK)
fig.legend(handles=[Line2D([], [], marker="o", ls="", color=BLUE, label="Brain"), Line2D([], [], marker="o", ls="", color=GREY, label="Silicon, observed or specified"),
                    Line2D([], [], marker="D", ls="", markerfacecolor="white", color=GREY, label="Silicon, modeled")],
           loc="upper right", ncol=3, frameon=False, fontsize=7.5, bbox_to_anchor=(0.98, 1.0))
fig.savefig("figs/fig_devices.pdf", bbox_inches="tight"); fig.savefig("figs/fig_devices.png", dpi=100, bbox_inches="tight"); plt.close(fig)

# ---------- Figure 3: published ratios, grouped by indicator ----------
grp = [("Energy", [("Keller 2026, text", "human: lifecycle budget incl. transport and food supply", 1/31000, 1/311),
                   ("Baquero, text", "human: metabolic to per-capita electricity", 1/16200, 1/324),
                   ("Ren et al. 2024, US, 2B to 70B model", "human: residential electricity for the writing time", 0.00024/0.85, 0.020/0.85),
                   ("Ren et al. 2024, India, 70B model", "human: residential electricity for the writing time", 1/3.4, 1/3.4)]),
       ("CO$_2$e emissions", [("Tomlinson et al. 2024, images", "human: share of per-capita annual footprint", 1/2900, 1/310),
                   ("Tomlinson et al. 2024, text", "human: share of per-capita annual footprint", 1/1500, 1/130),
                   ("Woo 2025, USACO programs, least efficient model", "human: the programmer's computer for a four-hour session", 5, 19),
                   ("Cheung et al. 2025, 12 tasks, LLM-assisted workflow (mean)", "human: the developer's computer only", 32.72, 32.72)])]
def f3(v): return f"{v:.2g}" if v >= 0.01 else sci(v)
fig, ax = plt.subplots(figsize=(6.6, 3.9)); yy = 0
for gname, items in grp:
    ax.text(1.1e-12, yy, gname, fontsize=8, fontweight="bold", va="center", color=INK); yy -= 1
    for nm, alloc, lo, hi in items:
        ax.plot([lo, hi], [yy, yy], color=GREY, lw=2, solid_capstyle="round", zorder=2); ax.scatter([math.sqrt(lo*hi)], [yy], s=26, color=GREY, zorder=3)
        ax.text(hi*1.6, yy, f3(lo) if lo == hi else f"{f3(lo)} to {f3(hi)}", va="center", ha="left", fontsize=7.5)
        ax.text(1.1e-12, yy+0.17, nm, fontsize=7.6, va="center", color=INK); ax.text(1.1e-12, yy-0.24, alloc, fontsize=6.6, va="center", color=INK2); yy -= 1
    yy -= 0.3
ax.plot([1, 1], [yy+0.6, 0.6], color=INK2, lw=0.8); ax.text(0.8, 0.25, "AI lower", fontsize=7.5, color=INK2, ha="right"); ax.text(1.25, 0.25, "AI higher", fontsize=7.5, color=INK2, ha="left")
ax.set_yticks([]); ax.set_xscale("log"); ax.set_xlim(1e-12, 3e3); ax.set_ylim(yy+0.6, 0.7); ax.spines["left"].set_visible(False)
ax.set_xticks([1e-5, 1e-4, 1e-3, 1e-2, 1e-1, 1, 10, 100, 1000]); ax.spines["bottom"].set_bounds(1e-5, 3e3); ax.minorticks_off()
ax.set_xlabel("Published AI ÷ human ratio per unit of output, as each study defines it", x=0.75)
fig.savefig("figs/fig_ratios.pdf", bbox_inches="tight"); fig.savefig("figs/fig_ratios.png", dpi=100, bbox_inches="tight"); plt.close(fig)

# ---------- Figure 4: decode ----------
fig, ax = plt.subplots(figsize=(6.6, 3.4))
for ctx, c, nm in ((8000, BLUE, "8,000-token context"), (32000, ORANGE, "32,000-token context"), (128000, AQUA, "128,000-token context")):
    bm = dec[ctx]["bmax"]; B = np.unique(np.round(np.logspace(0, math.log10(bm), 80)).astype(int))
    ax.plot(B, [etok(b, ctx) for b in B], color=c, lw=2); ax.scatter([bm], [etok(bm, ctx)], s=26, color=c, zorder=3)
    ax.text(bm*1.15, etok(bm, ctx), f"{nm}\n$B_{{max}}$={bm:,}, {etok(bm, ctx):.2g} J", va="center", fontsize=7.5)
    ax.plot([1, 4000], [dec[ctx]["floor"]]*2, color=c, lw=0.8, ls=(0, (4, 3)))
    ax.text(1.1, dec[ctx]["floor"]*1.12, f"KV floor {dec[ctx]['floor']:.2g} J", fontsize=7, color=INK2, va="bottom")
bm = dec[128000]["bmax"]; B = np.unique(np.round(np.logspace(0, math.log10(bm), 60)).astype(int))
ax.plot(B, [2*etok(b, 128000) for b in B], color=AQUA, lw=1.2, ls=(0, (1, 2)))
ax.text(bm*1.15, 2*etok(bm, 128000), "128,000 tokens at half of\npeak bandwidth (assumed): 2$\\times$", va="center", fontsize=7, color=INK2)
ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xlim(1, 12000); ax.set_ylim(0.08, 30)
ax.set_xlabel("Batch size $B$ (concurrent streams)"); ax.set_ylabel("Decode energy per token (J)")
ax.set_title("Memory-only model at peak bandwidth (64 TB/s), fixed rated node power (14.3 kW) and zero memory reserve", loc="left", fontsize=8.0, color=INK)
ax.annotate("36-fold: memory-only gain", xy=(1367, etok(1367, 8000)), xytext=(6, 0.26), fontsize=7, color=INK2, arrowprops=dict(arrowstyle="-", color=INK2, lw=0.6))
ax.grid(True, which="major", color=GRID, lw=0.6); ax.set_axisbelow(True)
fig.savefig("figs/fig_decode.pdf", bbox_inches="tight"); fig.savefig("figs/fig_decode.png", dpi=100, bbox_inches="tight"); plt.close(fig)

# ---------- Figure 5: scenarios ----------
import matplotlib.colors as mc
keys = list(sc)
# evidence per tier: "g" GPU energy measured, "n" node energy measured with an assumed PUE, "m" modeled, extrapolated or assumed
groups = [("Metered machine energy", [(keys[0], sc[keys[0]], False, "gmm"), (keys[1], sc[keys[1]], False, "gmm"),
                                       (keys[2], sc[keys[2]], True, "gnn"), (keys[3], sc[keys[3]], True, "gnn")]),
          ("Modeled or token-based machine energy", [(k, sc[k], False, "mmm") for k in keys[4:]])]
def g3(v): return f"{v:,.0f}" if v >= 100 else f"{v:.3g}"
fig, ax = plt.subplots(figsize=(6.6, 3.7)); yy = 0; ticks = []; labs = []
for gname, items in groups:
    ax.text(2.2e-3, yy, gname, fontsize=7.8, color=INK, fontweight="bold", va="center"); yy -= 1
    for nm, (s_, o_, l_), lb, ev in items:
        ax.plot([l_, s_], [yy, yy], color=GREY, lw=1.2, zorder=1)
        for v, al, e in ((s_, 0.35, ev[0]), (o_, 0.65, ev[1]), (l_, 1.0, ev[2])):
            col = mc.to_rgba(BLUE, al); edge = mc.to_rgba(BLUE, max(al, 0.55))
            mk = {"g": "o", "n": "s", "m": "o"}[e]
            ax.scatter([v], [yy], s=36, marker=mk, facecolors=("white" if e == "m" else col), edgecolors=edge, zorder=3, linewidths=1.2)
        if lb:
            ax.annotate("", xy=(s_*4.2, yy), xytext=(s_*1.35, yy), arrowprops=dict(arrowstyle="->", color=INK2, lw=0.9))
        ax.text(max(s_*(5.2 if lb else 2.2), 1.5), yy, ("at $p=1$: " if lb else "") + f"{g3(s_)} / {g3(o_)} / {g3(l_)}", va="center", fontsize=7, color=INK2)
        ticks.append(yy); labs.append(nm); yy -= 1
    yy -= 0.35
ax.axvline(1, color=INK2, lw=0.8); ax.text(0.8, 0.9, "model uses less", ha="right", fontsize=7.5, color=INK2); ax.text(1.25, 0.9, "model uses more", ha="left", fontsize=7.5, color=INK2)
ax.set_yticks(ticks); ax.set_yticklabels(labs, fontsize=7.4); ax.set_xscale("log"); ax.set_xlim(2e-3, 3e3); ax.set_ylim(yy+0.6, 1.4)
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False)
ax.set_xlabel(r"$\Psi$ = model energy $\div$ human energy per correct result   (labels: $\Psi_S$ / $\Psi_O$ / $\Psi_L$)")
ax.legend(handles=[Line2D([], [], marker="o", ls="", color=mc.to_rgba(BLUE, 0.35), label="tier S: brain vs. accelerator"), Line2D([], [], marker="o", ls="", color=mc.to_rgba(BLUE, 0.65), label="tier O: body vs. active facility"),
                   Line2D([], [], marker="o", ls="", color=BLUE, label="tier L: loaded human vs. loaded facility"), Line2D([], [], marker="o", ls="", color=INK2, label="filled circle: GPU energy measured"),
                   Line2D([], [], marker="s", ls="", color=INK2, label="square: node energy measured, PUE 1.2 assumed"), Line2D([], [], marker="o", ls="", markerfacecolor="white", color=INK2, label="open: modeled, extrapolated or assumed"),
                   Line2D([], [], marker=r"$\rightarrow$", ls="", color=INK2, label="arrow: point drawn at $p=1$; the ratio lies to its right")],
          fontsize=6.8, frameon=False, loc="upper center", bbox_to_anchor=(0.36, -0.16), ncol=2)
fig.savefig("figs/fig_scenarios.pdf", bbox_inches="tight"); fig.savefig("figs/fig_scenarios.png", dpi=100, bbox_inches="tight"); plt.close(fig)

# ---------- Figure 6: training, GWh primary ----------
T = N["train"]; life = (T["Ed"]+T["Ec"])/1e3
rows = [("Person: development to age 20", T["Ed"]/1e3, None, "s", BLUE, True, "17.5 MWh (100 W assumed)"),
        ("Person: development plus career", life, None, "s", BLUE, True, "58.2 MWh (convention of tier L)"),
        ("BLOOM, final run, 2022", T["bloom"]["tot"]/1e3, None, "o", GREY, True, "0.69 GWh reported (0.43 dynamic + 0.26 idle)"),
        ("GPT-3, 2020", 1.287, None, "o", GREY, True, "1.29 GWh reported"),
        ("gpt-oss-120b, pretraining estimate", T["oss"]["MWh"]/1e3, [x/1e3 for x in (T["oss"]["load"][0], T["oss"]["load"][2])], "o", GREY, False, "2.4 GWh estimated from 2.1 M H100-hours"),
        ("DeepSeek-V3, full training", T["dsv3"]["MWh"]/1e3, [x/1e3 for x in (T["dsv3"]["load"][0], T["dsv3"]["load"][2])], "o", GREY, False, "3.2 GWh estimated from 2.79 M H800-hours"),
        ("gpt-oss-120b, fourfold allocation", T["oss4"]["MWh"]/1e3, None, "D", GREY, False, "9.6 GWh, scenario"),
        ("Grok 4, final run", 310.0, None, "^", GREY, False, "310 GWh, third-party estimate")]
fig, ax = plt.subplots(figsize=(6.6, 3.3))
for i, (nm, gwh, rng, mk, c, filled, lab) in enumerate(rows):
    y = len(rows)-1-i
    if rng: ax.plot(rng, [y, y], color=c, lw=2, solid_capstyle="round", zorder=2)
    ax.scatter([gwh], [y], s=34, marker=mk, facecolors=(c if filled else "white"), edgecolors=c, zorder=3, linewidths=1.3)
    k = gwh/life
    eq = ""
    ax.text((rng[1] if rng else gwh)*1.35, y, lab + eq, va="center", fontsize=7.0, color=INK2)
ax.scatter([T["oss"]["gpu_only"]/1e3], [len(rows)-1-4], s=26, marker="x", color=GREY, zorder=3, linewidths=1.2)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows][::-1]); ax.set_xscale("log"); ax.set_xlim(0.008, 3e5)
ax.tick_params(axis="y", length=0); ax.spines["left"].set_visible(False); ax.set_ylim(-0.6, len(rows)-0.4)
ax.set_xticks([0.01, 0.1, 1, 10, 100, 1000]); ax.set_xticklabels(["0.01", "0.1", "1", "10", "100", "1,000"]); ax.spines["bottom"].set_bounds(0.008, 1000); ax.minorticks_off()
ax.set_xlabel("Energy (GWh)", x=0.33); ax.grid(True, axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True)
ax.legend(handles=[Line2D([], [], marker="s", ls="", color=BLUE, label="human metabolic energy, assumed"), Line2D([], [], marker="o", ls="", color=GREY, label="energy reported by the source"),
                   Line2D([], [], marker="o", ls="", markerfacecolor="white", color=GREY, label="estimated from disclosed GPU-hours (bar: load 0.5 to 1.0)"), Line2D([], [], marker="x", ls="", color=GREY, label="GPUs only, no node or facility"),
                   Line2D([], [], marker="D", ls="", markerfacecolor="white", color=GREY, label="allocation scenario"), Line2D([], [], marker="^", ls="", markerfacecolor="white", color=GREY, label="third-party estimate")],
          fontsize=6.8, frameon=False, loc="upper center", bbox_to_anchor=(0.36, -0.17), ncol=2)
fig.savefig("figs/fig_training.pdf", bbox_inches="tight"); fig.savefig("figs/fig_training.png", dpi=110, bbox_inches="tight"); plt.close(fig)
