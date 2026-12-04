"""Recompute the principal numbers of v9 from primitives and check that each printed value occurs in the LaTeX source.
Usage: python3 tables_v9.py [energy_per_intelligence_v9.tex]"""
import sys, math
tex = open(sys.argv[1] if len(sys.argv) > 1 else "energy_per_intelligence_v9.tex").read()
ok = True
def chk(label, value, *strings):
    global ok
    miss = [s for s in strings if s not in tex]
    ok &= not miss
    print(("OK   " if not miss else "MISS ") + f"{label:<52}{value!s:<26}" + ("" if not miss else "  not printed: " + repr(miss)))
PS, PO, PL = 20.0, 115.0, 509.0            # W, tiers S, O, L (2,000 paid hours)
eS, eO, eL, rh = 1.75, 3.0*0.24/0.264, 3.0, 4.0  # J/token and human tokens/s
gfleet = 0.24/0.14
# --- AIME 2025/26
forms = [6.16, 6.24, 6.26, 6.55]; sbar = sum(forms)/4
coh = 60/sbar; lo, hi = 1.5, 50.0
chk("form-balanced mean", round(sbar, 4), "6.3025", "6.30")
chk("cohort Wh per correct S/O/L", (round(coh, 2), round(PO*3/sbar, 1), round(PL*3/sbar, 1)), "9.52", "54.7", "242.3")
chk("score floor 12-15 correct", (60/15, 60/12), "4 to 5\\,Wh")
chk("endpoints vs floor", (lo/5, lo/4, hi/5, hi/4), "0.30 to 0.38", "10 to 12.5")
chk("Psi_S endpoints", (round(lo/coh, 3), round(hi/coh, 2)), "0.158", "5.25")
chk("bracket: mean and wattage", (60/hi, round(lo*sbar/3, 2), round(hi*sbar/3, 1)), "above 1.2 correct", "3.15", "105.0")
chk("16.3 W reference", round(16.3*3/sbar, 2), "7.76")
chk("clock crossovers (min)", (round(lo/coh*180, 1), lo/4*180), "28.4", "67.5")
chk("single-request scenario", [round(lo*x, 1) for x in (2.9, 6.6, 18.5)], "4.4", "9.9", "27.8")
chk("break-even penalties", (round(coh/lo, 2), round(4/lo, 2)), "6.35", "2.67")
s26 = (6.26+6.55)/2; w26 = (4747*6.26+673*6.55)/(4747+673)
chk("2026 means and cohort", (round(s26, 3), round(w26, 3), round(60/s26, 2), round(60/w26, 1)), "6.405", "6.296", "9.37")
chk("2026 bound", (192/72*lo, round(60/s26*3/8, 2), 72/120), "4.0\\,Wh", "3.51", "60\\%")
chk("Psi_O, Psi_L fleet", (round(lo*1.56/(PO*3/sbar), 3), round(hi*1.56/(PO*3/sbar), 2), round(lo*gfleet/(PL*3/sbar), 3), round(hi*gfleet/(PL*3/sbar), 3)), "0.043", "1.42", "0.011", "0.354")
chk("tier-L margin", (round(1/(hi*gfleet/(PL*3/sbar)), 1), round(1/(lo*gfleet/(PL*3/sbar)))), "2.8 to 94")
chk("common-g threshold", [round(P*3/sbar/hi, 2) for P in (509, 509*2000/2500, 509*2000/1500)], "4.85", "3.88", "6.46")
# --- lone AIME 2022-24
f6 = [4.82, 4.40, 4.28, 4.40, 5.89, 5.45]; s6 = sum(f6)/6
EgWh = 313.2e3*17.531/29.802/3600
chk("lone stream GPU Wh, cohort, ratio", (round(EgWh, 1), round(60/s6, 2), round(EgWh/(60/s6), 2)), "51.2", "12.31", "4.16")
EfJ = 313.2e3*1.2
chk("lone stream O, L at p=1", (round(EfJ/(PO*720/(s6/15)), 2), round(EfJ/(PL*720/(s6/15)), 3)), "1.47", "0.333")
# --- coding attempt
J = 2989e3
chk("coding hours S/O/L", (round(J*0.559/PS/3600, 2), round(J*1.2/PO/3600, 2), round(J*1.2/PL/3600, 2)), "23.21", "8.66", "1.96")
chk("coding kWh, minutes, tokens", (round(J/3.6e6, 3), round(J*1.2/3.6e6, 3), round(J/1406/60, 1), round(J/58.383, -2)), "0.830", "0.996", "35.4", "51{,}200")
chk("p=0.5 body hours", round(J*1.2/PO/3600/0.5, 1), "17.3")
# --- parity identity and budgets
chk("parity expansion", [round(P/(rh*e), 1) for P, e in ((PS, eS), (PO, eO), (PL, eL))], "2.9", "10.5", "42")
chk("tokens per expert-hour", [round(P*3600/e, -2) for P, e in ((PS, eS), (PO, eO), (PL, eL))], "41{,}100", "151{,}800", "610{,}800")
chk("boundary factor", (round(PL/PS, 2), round(PL/PS/gfleet, 1), round(25.45/50, 3), round(0.75/(25.45/50), 2)), "25.45", "14.8", "0.509", "1.47")
# --- ARC-AGI-2
ceil = 0.25374978/10e-6; p = 0.9416667
chk("ARC price ceiling", round(ceil), "25{,}375")
for H in (468.10, 559.36):
    b = [p*P*H/e for P, e in ((PS, eS), (PO, eO), (PL, eL))]
    chk(f"ARC budgets at {H} s", [round(x) for x in b], *["{:,}".format(round(x)).replace(",", "{,}") for x in b])
chk("ARC proxy at f=1, tier S", (round(ceil/(p*PS*559.36/eS), 2), round(ceil/(p*PS*468.10/eS), 2)), "4.22--5.04")
# --- training
Ed, Ec = 20*8760*100/1e6, 509*80000/1e6; d = Ed/Ec
ET = 2.1e6*1.1475e3
am, ah = lo*gfleet, PL*3/sbar
chk("delta, E_d, E_c (MWh)", (round(d, 4), Ed, Ec), "0.4303", "17.52", "40.72")
chk("pretraining GWh at load .5/.75/1", [round(2.1e6*10.2/8*l*1.2/1e6, 2) for l in (0.5, 0.75, 1.0)], "1.61", "2.41", "3.21")
chk("answers: parity / equal / neutral", (round(ET/(ah*(1+d)-am)/1e6, 2), round(ET/am/1e6), round(ET/(d*am)/1e9, 2)), "7.01", "937", "2.18")
chk("ratios and share", (round((ET/am)/(ET/(ah*(1+d)-am)), 1), round(1/d*(ET/am)/(ET/(ah*(1+d)-am)), 1), round(100*(1-am/(ah*(1+d))), 2)), "133.8", "310.9", "99.26")
chk("parity at load 0.5 / 1.0, perfect scorer", (round(ET/0.75*0.5/(ah*(1+d)-am)/1e6, 2), round(ET/0.75/(ah*(1+d)-am)/1e6, 2), round(ET/(PL*3/15*(1+d)-am)/1e6, 2)), "4.67", "9.34", "16.85")
b = PL*(1+d)/(rh*3.7)
chk("token thresholds", (round(b, 2), f"{ET*3600/(b-3):.3e}", f"{ET*3600/3:.3e}", f"{ET*3600/(d*3):.2e}"), "49.19", "1.878", "2.892", "6.72")
chk("Grok 4 conversions (GWh)", (round(246e6*1.1475/1e6), round(246e6*0.7*2.03*1.2*0.75/1e6)), "282", "315")
chk("K* and flow", (round(ET/1e6/(Ec*(1+d-1.2))), [round((1+r)/(1+d), 2) for r in (0.5, 1, 2)]), "257", "1.05", "1.40", "2.10")
chk("decode time for 40,000 tokens", round(40000/44.5), "899")
print("\nALL PRINTED VALUES FOUND" if ok else "\nSOME VALUES MISSING")
