"""Section 8.2.6 (v31), after the review of v30. Replaces landauer_scale.py.
(a) Prices per elementary event, in joules per event. The thermal energy k_B T ln 2 is printed as an energy scale only:
    no count of erased or newly retained bits is identified for these events.
(b) CIFAR-10: energy per bit of label information, bounded on both sides. With e the mean energy per attempt (failures
    included), q the accuracy and uniform labels on ten classes,
        L(q) = log2 10 - h2(q) - (1-q) log2 9  <=  I(Y; Yhat)  <=  log2 10      (Fano; entropy ceiling)
    so e/log2 10 <= e/I <= e/L(q). For the human cohort I is also estimated directly (cifar10h_information.json).
(c) Robustness of the comparison to the unit: for two solvers at accuracy >= q0 on the same balanced distribution the
    ratio of energies per label bit differs from the ratio of energies per image by a factor within [1/r, r],
    r = log2 10 / L(q0); the ratio per correct result differs by a factor within [q0, 1/q0].
(d) AIME under a separate convention: energy per accepted answer divided by the at most log2 1000 bits of an answer
    string; wrong attempts cost energy and receive no credit. Not a bound on e/I(Y; Yhat).
Writes numbers_v31.json."""
import json, math
import intrinsic_estimate as E
N = E.N
KB = 1.380649e-23
def thermal(T): return KB * T * math.log(2)
H2 = lambda q: -q*math.log2(q) - (1-q)*math.log2(1-q)
CEIL = math.log2(10)
def L(q, k=10): return math.log2(k) - H2(q) - (1-q)*math.log2(k-1)
HI = json.load(open("cifar10h_information.json")); HP = HI["pooled"]
# ---- (a) event prices
EVENTS = [("One vesicle released, rodent price list", "bio", N["fJ_release"]*1e-15, 310.0, "calculated budget entry"),
          ("One bouton traversed by a spike, rodent price list", "bio", N["fJ_bouton"]*1e-15, 310.0, "calculated budget entry"),
          ("One 8-bit addition, 45 nm", "machine", 0.03e-12, 300.0, "published estimate")]
events = [dict(label=a, side=b, J=c, T=d, status=s, thermal_units=c/thermal(d)) for a, b, c, d, s in EVENTS]
# ---- (b) label information, both bounds; e is energy per attempt (per image)
def row(label, side, e, q, status, direct=None):
    r = dict(label=label, side=side, e_J=e, q=q, L=L(q), lo=e/CEIL, hi=e/L(q), status=status)
    if direct: r.update(direct)
    return r
chips = {n_: (e, a, s) for n_, e, a, s in N["chips"]}
ROWS = [row("Tissue-priced network, rodent prices", "bio", N["base_rodent"]["uJ_image"]*1e-6, N["base_rodent"]["q"], "estimate; software score"),
        row("Tissue-priced network, human prices", "bio", N["base_human"]["uJ_image"]*1e-6, N["base_human"]["q"], "estimate; software score"),
        row("Binary-network chip, 3.8 uJ per image", "machine", 3.8e-6, chips["Bankman et al., 28 nm"][1], "measured"),
        row("Binary-network chip, 14.4 uJ per image", "machine", 14.4e-6, chips["BinarEye, 28 nm"][1], "measured"),
        row("Spiking chip, 164 uJ per image", "machine", chips["TrueNorth, spiking"][0]*1e-6, chips["TrueNorth, spiking"][1], "measured"),
        row("Mixed-precision chip, 12 uJ per image", "machine", 12e-6, 0.922, "measured, convolutions only"),
        row("Person, 1.79 s per decision at 20 W", "bio", HP["e_J"], HP["q"], "measured time, assumed power",
            direct=dict(I=HP["I"], I_ci=HI["ci95"]["I"], J_per_bit=HP["J_per_bit"], J_per_bit_ci=HI["ci95"]["J_per_bit"], bits_per_s=HP["bits_per_s"], bits_per_s_ci=HI["ci95"]["bits_per_s"],
                        bits_per_s_bounds=[HP["bits_per_s_lo"], HP["bits_per_s_hi"]], H_Y=HP["H_Y"]))]
# ---- (c) robustness of a ratio to the unit
def unit_factor(q0): return CEIL / L(q0)
ROBUST = {q0: dict(L=L(q0), per_bit=unit_factor(q0), per_correct=1/q0) for q0 in (0.86, 0.90, 0.93)}
# at the 90% floor: machine rows against the network, per image and per label bit (each solver's own bounds)
net = [ROWS[0], ROWS[1]]
mach90 = [("ChewBaccaNN, larger network (simulated)", 7.3e-6, 0.915), ("Marsellus 0.5 V", 12e-6, 0.922), ("Marsellus 0.65 V", 20e-6, 0.922)]
per_image = [min(e for _, e, _ in mach90)/net[1]["e_J"], max(e for _, e, _ in mach90)/net[0]["e_J"]]
per_bit = [min(e/CEIL for _, e, q in mach90)/net[1]["hi"], max(e/L(q) for _, e, q in mach90)/net[0]["lo"]]
# ---- (d) AIME, credited-payload convention
WH, PAY, POOL = 3600.0, math.log2(1000), math.log2(60)
AIME = dict(payload_bits=PAY, pool_bits=POOL, student_Wh=[4, 5], machine_Wh=[1.5, 50],
            student_J_per_bit=[4*WH/PAY, 5*WH/PAY], machine_J_per_bit=[1.5*WH/PAY, 50*WH/PAY], pool_factor=PAY/POOL,
            counterexample=dict(acc=0.8, per_label_bit=1/PAY, per_credited_bit=1/(0.8*PAY), excess=1/0.8 - 1))
OUT = dict(thermal_300=thermal(300.0), thermal_310=thermal(310.0), events=events, ceil=CEIL, rows=ROWS, robust=ROBUST, floor90=dict(per_image=per_image, per_bit=per_bit), aime=AIME,
           human=dict(HI), pythia=dict(bits_per_token=math.log2(10.83/7.92), tokens=1e9, joules=4.4e9, bits_per_J=math.log2(10.83/7.92)*1e9/4.4e9))
if __name__ == "__main__":
    json.dump(OUT, open("numbers_v31.json", "w"), indent=1)
    for e in events: print(f"EVENT {e['label']:52s} {e['J']:.3g} J  = {e['thermal_units']:.3g} x kT ln2 at {e['T']:.0f} K  [{e['status']}]")
    for r in ROWS:
        u = 1e6 if r["e_J"] < 1 else 1
        print(f"ROW {r['label']:42s} q={r['q']:.4f} L={r['L']:.3f}  {r['lo']*u:.2f}-{r['hi']*u:.2f} {'uJ' if u > 1 else 'J'}/bit  [{r['status']}]", {k: r[k] for k in ("I", "J_per_bit", "bits_per_s") if k in r})
    print("ROBUST", ROBUST); print("floor90 per image", per_image, "per bit", per_bit)
    print("AIME", AIME); print("PYTHIA", OUT["pythia"]); print("human bounds bits/s", HP["bits_per_s_lo"], HP["bits_per_s_hi"], HI["ci95"])
