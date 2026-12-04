"""Checks the v13 arithmetic of Sections 5.2 and 7 (comparability, conjecture, variation) against the LaTeX source. Run after tables_v9.py.
Replaces tables_v11.py, whose operation-count, Landauer and megawatt figures were withdrawn in v13."""
import sys, math
tex = open(sys.argv[1] if len(sys.argv) > 1 else "energy_per_intelligence_v13.tex").read(); ok = True
def chk(label, value, *strings):
    global ok
    miss = [s for s in strings if s not in tex]; ok &= not miss
    print(("OK   " if not miss else "MISS ") + f"{label:<44}{value!s:<40}" + ("" if not miss else " not printed: " + repr(miss)))
def absent(label, *strings):
    global ok
    found = [s for s in strings if s in tex]; ok &= not found
    print(("OK   " if not found else "STALE ") + f"{label:<44}" + ("withdrawn text absent" if not found else "still present: " + repr(found)))
rows = [(0.158, 0.043, 0.011, "m", 1), (5.25, 1.42, 0.354, "m", 1), (4.16, 1.47, 0.333, "m", 0), (46.4, 17.3, 3.91, "m", 0), (2.1, 0.63, 0.14, "s", 1), (0.52, 0.14, 0.035, "t", 1), (1.07, 0.29, 0.072, "t", 1)]
gm = lambda v: math.exp(sum(map(math.log, v))/len(v))
S = [r[0] for r in rows]; sc = [r for r in rows if r[4]]
chk("scored range S / O / L", ([min(r[k] for r in sc) for k in range(3)], [max(r[k] for r in sc) for k in range(3)]), "0.16 and 5.3", "0.043 and 1.4", "0.011 and 0.35")
chk("scored fold and gm (S, O, L)", (round(50/1.5, 1), [round(gm([r[k] for r in sc]), 3) for k in range(3)]), "=33$-fold", "0.994", "0.275", "0.067")
chk("machine ahead at L, scored rows", (round(242.285/(50*0.24/0.14), 1), round(242.285/(1.5*0.24/0.14))), "2.8 to 94")
absent("rounded reciprocal", "2.8 to 91")
chk("gm: all seven at p=1 (S, O, L)", [round(gm([r[k] for r in rows]), 3) for k in range(3)], "2.11", "0.631", "0.151")
chk("gm: four metered at p=1", [round(gm([r[k] for r in rows if r[3] == "m"]), 3) for k in range(3)], "3.56", "1.12", "0.267")
chk("gm: two AIME endpoints", round(math.sqrt(0.158*5.25), 3), "0.911", "0.91 ")
chk("arithmetic mean, tier L at p=1", round(sum(r[2] for r in rows)/7, 3), "0.694")
chk("bounds on unreported success", (4.16/100, 46.4/100, 46.4/0.25, round(46.4/4.16, 1)), "0.042", "0.46", "185.6", "11.2")
chk("boundary factor by row", [round(25.45/g, 1) for g in (0.24/0.14, 2.040, 2.147)], "=14.8$", "=12.5$", "=11.9$")
chk("service ties on the cheapest board", [round(x/1.5, 2) for x in (4, 5, 60/6.3025)], "2.67", "3.33", "6.35")
chk("token identity, closed model on AIME", (round(1.75/5, 2), round(5/1.75, 2), round(0.35*3.7, 2), round(0.35*3.7*0.396/0.9813, 2)), "=0.35$", "2.86", "=1.30$", "=0.52$")
chk("marginal illustration", ([1*3/15, 1*3/12], [round(0.2/1.5, 3), round(0.25/1.5, 3)]), "=0.20$", "=0.25$", "0.133", "0.167")
chk("supply at unity; node over brain", (round(1e6/509), 14300/20), "1{,}965", "=715$")
absent("withdrawn in v13", "13{,}000", "three and a half of the six", "Three of the seven rows", "2.0 to 2.8 orders", "1.4\\times10^{8}", "geometric mean of 2.1 at")
print("\nALL CHECKS PASS" if ok else "\nSOME CHECKS FAIL")
