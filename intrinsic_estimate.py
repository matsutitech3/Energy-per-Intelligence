"""Section 7 and Appendix H (v29): a published spiking classifier for CIFAR-10, priced with the energy budgets of
cortical components, set against chips. Revised after the review of v28:
  - the circuit is counted layer by layer from the released network definition (IBM/equivalent-training-ReLUnetwork-SNN,
    commit 079607f, CIFAR branch): 13 same-padded 3x3 convolutions, five pooling stages, a 512-unit dense layer, 10 readouts;
  - presynaptic spikes, boutons traversed and vesicles released are counted separately, so that each multiplier is applied
    to the component it changes;
  - every circuit value is reported per image and, separately, per correct result at the software score of the source;
  - the high and low ends are selected scenarios with their parameters, not a range with a probability;
  - break-even occupancy, service schedules, accuracy floors and a measured behavioural window (CIFAR-10H) are added.
Writes numbers_v29.json."""
import json, math
NA = 6.02214076e23
# ---------------------------------------------------------------- price list, rodent neocortex
ATP_REST = 3.42e8 + 1.02e8            # ATP/s: resting potential of a neuron and one glial cell (Attwell & Laughlin 2001)
ATP_VESICLE = 1.64e5                  # ATP per vesicle released (Attwell & Laughlin 2001; Harris et al. 2012)
ATP_AP = 1.2e8                        # ATP per action potential of the reference neuron, as printed in the price list
BOUTONS, P_REL = 8000, 0.25           # reference neuron: boutons on its axon, release probability per bouton
REL_PER_SPIKE = BOUTONS * P_REL       # 2000 vesicles per spike in the reference neuron
ATP_BOUTON = ATP_AP / BOUTONS         # axon cost per bouton traversed by a spike
ATP_SPIKE_ALLIN = ATP_AP + REL_PER_SPIKE * ATP_VESICLE     # 4.48e8; Harris et al. print "about 4.5e8"
HARRIS_ALLIN = 4.5e8
SIGNAL_SHARE_REST = 0.20              # share of SIGNALLING energy at 4 Hz (Howarth et al. 2012)
ATP_SIGNAL = ATP_REST / SIGNAL_SHARE_REST                  # 2.22e9 ATP/s per neuron at 4 Hz
HOUSE_OF_TOTAL = 0.25                 # housekeeping as a share of TOTAL energy (Harris et al. 2012, after Attwell & Laughlin)
ATP_HOUSE = ATP_SIGNAL * HOUSE_OF_TOTAL / (1 - HOUSE_OF_TOTAL)   # 7.4e8 ATP/s per neuron, charged per neuron-second
HARRIS_BG = 3e6 / 2.5e-3              # Harris et al.: about 3e6 ATP per 2.5 ms on resting potentials and housekeeping
ATP_EVENT = ATP_VESICLE + ATP_AP / REL_PER_SPIKE           # a release with its four boutons' share of the axon
GLUCOSE_J_PER_MOL, ATP_PER_GLUCOSE = 2.87e6, 32.0          # assumed
J = GLUCOSE_J_PER_MOL / ATP_PER_GLUCOSE / NA
H_EVENT = 3.3                                              # Lennie 2003
H_REST = (8.6e8 + 3.1e8) / ATP_REST                        # 2.64
def w_glu(x): return x * 1e-6 * GLUCOSE_J_PER_MOL / 60.0   # umol glucose per neuron per minute -> W
W_CORTEX, W_CORTEX_SD, W_BRAIN = w_glu(1.50e-8), w_glu(0.49e-8), w_glu(5.79e-9)   # Herculano-Houzel 2011
W_PRICE_4HZ = (ATP_SIGNAL + ATP_HOUSE) * J
# ---------------------------------------------------------------- the circuit, layer by layer
CFG = [64, 64, "pool", 128, 128, "pool", 256, 256, 256, "pool", 512, 512, 512, "pool", 512, 512, 512, "pool"]
DENSE, CLASSES, N_IN, C_IN = 512, 10, 32, 3
LAYERS = []        # name, width, c_in, c_out, units, links_padded, links_in_image, source ('input' | 'layer' | 'pooled')
n, c, src, k = N_IN, C_IN, "input", 0
for f in CFG:
    if f == "pool": n //= 2; src = "pooled"; continue
    k += 1
    LAYERS.append(dict(name=f"conv{k}", width=n, c_in=c, c_out=f, units=f*n*n, links=9*n*n*c*f, links_in=(3*n-2)**2*c*f, source=src))
    c, src = f, "layer"
flat = c * n * n
LAYERS.append(dict(name="dense", width=1, c_in=flat, c_out=DENSE, units=DENSE, links=flat*DENSE, links_in=flat*DENSE, source=src))
LAYERS.append(dict(name="readout", width=1, c_in=DENSE, c_out=CLASSES, units=CLASSES, links=DENSE*CLASSES, links_in=DENSE*CLASSES, source="layer"))
for i, L in enumerate(LAYERS):       # deliveries per spike of one unit of this layer (pooling: one of four units is passed on)
    nxt = LAYERS[i+1] if i + 1 < len(LAYERS) else None
    L["fanout"] = 0.0 if nxt is None else nxt["links"] / L["units"]
CONV_UNITS = sum(L["units"] for L in LAYERS if L["name"].startswith("conv"))
NEUR = sum(L["units"] for L in LAYERS)                     # charged units: convolution outputs, the dense layer, the readouts
CONN = sum(L["links"] for L in LAYERS)                     # full padded kernel uses, plus dense links
CONN_IN = sum(L["links_in"] for L in LAYERS)               # taps that fall inside the image, plus dense links
WEIGHTS = sum(9*L["c_in"]*L["c_out"] for L in LAYERS if L["name"].startswith("conv")) + flat*DENSE + DENSE*CLASSES
INPUT_UNITS = N_IN * N_IN * C_IN                           # the input encoder: not charged as neurons (sensor side)
V28 = dict(neurons=276490, connections=313201664)          # what v28 printed: it omitted the 512-unit dense layer
F0, T0 = 0.20, 0.15
ACC = {0.20: 0.9327, 0.38: 0.9369}                         # software scores of the source (Stanojevic et al. 2024, Table 2)
# ---- deliveries per image under each counting convention
def deliveries(f=F0, in_image=False, input_full=False, pooled=None):
    """pooled: None -> every link sees its source fire with probability f; 'indep' -> a pooled source is silent only if
    all four are; 'disjoint' -> the four never fire together."""
    d = 0.0
    for L in LAYERS:
        l = L["links_in"] if in_image else L["links"]
        p = f
        if L["source"] == "input" and input_full: p = 1.0
        if L["source"] == "pooled" and pooled == "indep": p = 1 - (1 - f)**4
        if L["source"] == "pooled" and pooled == "disjoint": p = min(1.0, 4*f)
        d += p * l
    return d
D0 = deliveries()
SPIKES0 = F0 * NEUR
def deliveries_bound(reverse, f=F0):      # all spikes placed in the layers of lowest, or highest, fan-out, at the same mean
    budget, ev = f * NEUR, 0.0
    for L in sorted(LAYERS, key=lambda L: L["fanout"], reverse=reverse):
        take = min(L["units"], budget); ev += take * L["fanout"]; budget -= take
    return ev + f * LAYERS[0]["links"]    # the input layer's deliveries are not redistributed
D_UNIFORM = sum(F0 * L["units"] * L["fanout"] for L in LAYERS) + F0 * LAYERS[0]["links"]
# ---------------------------------------------------------------- the energy of the circuit
def circuit(f=F0, t=T0, human=False, sites=1.0, mvr=1.0, repl=1.0, d=None, ap_rule="bouton", q=None):
    """sites: expected releases per active link per spike, with their boutons (more release sites on the same axon);
    mvr: vesicles per release at the same boutons; repl: replication of cells and links (fixed-sign cells);
    d: deliveries per image (default: f times the padded links); ap_rule: axon cost per bouton traversed or per spike."""
    he, hr = (H_EVENT, H_REST) if human else (1.0, 1.0)
    d = (f / F0) * D0 if d is None else d
    spikes = f * NEUR * repl
    releases = d * repl * sites * mvr
    boutons = d * repl * sites / P_REL
    e_bg = NEUR * repl * (ATP_REST + ATP_HOUSE) * t * J * hr
    e_rest = NEUR * repl * ATP_REST * t * J * hr
    e_axon = (boutons * ATP_BOUTON if ap_rule == "bouton" else spikes * ATP_AP) * J * he
    e_rel = releases * ATP_VESICLE * J * he
    img = e_bg + e_axon + e_rel
    q = ACC.get(f, ACC[F0]) if q is None else q
    return dict(spikes=spikes, deliveries=d*repl, boutons=boutons, releases=releases, uJ_bg=e_bg*1e6, uJ_rest=e_rest*1e6, uJ_house=(e_bg-e_rest)*1e6,
                uJ_axon=e_axon*1e6, uJ_release=e_rel*1e6, uJ_events=(e_axon+e_rel)*1e6, uJ_image=img*1e6, q=q, uJ=img*1e6/q,
                uW_bg=e_bg*1e6/t, share_bg=e_bg/img)
base_r, base_h = circuit(), circuit(human=True)
def f_(**kw): return circuit(**kw)["uJ"] / base_r["uJ"]
SENS = [
 ("Human prices in place of rodent", f_(human=True), f_(human=True)),
 ("Occupied for one second in place of 150 ms", f_(t=1.0), f_(t=1.0)),
 ("Occupied for 480 ms: 15 layers of 16 steps of 2 ms", f_(t=0.48), f_(t=0.48)),
 ("5 to 20 release sites per link, each with its bouton", f_(sites=5), f_(sites=20)),
 ("5 to 20 vesicles per link at the same boutons", f_(mvr=5), f_(mvr=20)),
 ("Separate excitatory and inhibitory cells (cells and links replicated)", f_(repl=1.5), f_(repl=2.0)),
 ("0.38 spikes per unit in place of 0.20", f_(f=0.38), f_(f=0.38)),
 ("Axon charged per spike in place of per bouton", f_(ap_rule="spike"), f_(ap_rule="spike")),
 ("Deliveries: in-image taps only; pooled sources (independent to disjoint)", f_(d=deliveries(in_image=True)), f_(d=deliveries(pooled="disjoint", input_full=True))),
 ("All spikes in the layers of lowest, or highest, fan-out", f_(d=min(deliveries_bound(False), deliveries_bound(True))*D0/D_UNIFORM), f_(d=max(deliveries_bound(False), deliveries_bound(True))*D0/D_UNIFORM)),
 ("Price list rescaled to the measured rate of cortex", W_CORTEX/W_PRICE_4HZ, W_CORTEX/W_PRICE_4HZ),
 ("Two glial cells per neuron; 30 ATP per glucose", 1.0 + NEUR*1.02e8*T0*J*1e6/ACC[F0]/base_r["uJ"], 32/30.0),
]
# ---- selected scenarios (parameters printed with each; no probability attaches to the span)
SCEN = [
 ("Rodent prices, 100 ms", dict(t=0.10), "software score known: 93.27%"),
 ("Rodent base: 150 ms", dict(), "software score known: 93.27%"),
 ("Human base: 150 ms", dict(human=True), "software score known: 93.27%"),
 ("Rodent prices, held for the measured decision time", None, "software score known: 93.27%"),
 ("Human prices, one second, 0.38 spikes, 5 release sites, fixed-sign cells at 1.5", dict(human=True, t=1.0, f=0.38, sites=5, repl=1.5), "score unknown under release noise and sign constraints"),
 ("The same with 20 release sites: a mechanical stress test", dict(human=True, t=1.0, f=0.38, sites=20, repl=1.5), "score unknown; no claim of plausibility"),
]
# ---------------------------------------------------------------- measured behavioural window (CIFAR-10H), if computed
try: H10 = json.load(open("cifar10h_window.json"))
except Exception: H10 = None
T_BEHAV = H10["le10s"]["mean_s"] if H10 else None
SCEN[3] = (SCEN[3][0], dict(t=T_BEHAV), SCEN[3][2])
scen = [(lab, kw, circuit(**kw), note) for lab, kw, note in SCEN]
low, high, stress = scen[0][2], scen[4][2], scen[5][2]
topdown = [NEUR*W_BRAIN*T0*1e6, NEUR*W_CORTEX*T0*1e6, NEUR*(W_CORTEX+W_CORTEX_SD)*T0*1e6]
BRAIN_W, VENTRAL_W = 20.0, 0.5
organ_150_J, ventral_mJ = BRAIN_W*T0, VENTRAL_W*T0*1e3
# ---------------------------------------------------------------- machine side: label, uJ per image, accuracy, status
CHIPS = [("ChewBaccaNN, 22 nm", 1.3, 0.868, "simulated"), ("ChewBaccaNN, 22 nm, larger network", 7.3, 0.915, "simulated"),
         ("Bankman et al., 28 nm", 3.8, 0.8605, "measured"), ("BinarEye, 28 nm", 14.4, 0.8605, "measured"),
         ("Knag et al., 10 nm", 5.2, 0.8605, "as listed"), ("TrueNorth, spiking", 1e6*0.2044/1249, 0.8341, "measured"),
         ("Marsellus, 22 nm, 0.5 V", 12.0, 0.922, "measured, partial boundary"), ("Marsellus, 22 nm, 0.65 V", 20.0, 0.922, "measured, partial boundary")]
chips_pc = [(n_, e/a, a, s) for n_, e, a, s in CHIPS]
pc = {n_: e for n_, e, a, s in chips_pc}
bin_pc = [e for n_, e, a, s in chips_pc if "TrueNorth" not in n_ and "Marsellus" not in n_]
meas_pc = [e for n_, e, a, s in chips_pc if s == "measured"]
tn_pc = pc["TrueNorth, spiking"]
SILICON_ADDS_uJ = D0 * 0.03e-12 * 1e6                      # additions only: an arithmetic subtotal (Horowitz 2014)
ratio_all = [min(e for n_, e, a, s in chips_pc) / high["uJ"], max(e for n_, e, a, s in chips_pc) / low["uJ"]]
ratio_measured = [min(meas_pc) / high["uJ"], max(meas_pc) / low["uJ"]]
ratio_bases = [min(bin_pc)/base_h["uJ"], max(bin_pc)/base_r["uJ"]]
# ---- accuracy floors: which rows qualify, and the ratio of machine to circuit among them
def floor(th):
    rows = [(n_, e, a, s) for n_, e, a, s in chips_pc if a >= th]
    circ = ACC[F0] >= th
    r = None if not rows or not circ else [min(e for _, e, _, _ in rows)/base_h["uJ"], max(e for _, e, _, _ in rows)/base_r["uJ"]]
    return dict(machine=[(n_, round(e, 2), a, s) for n_, e, a, s in rows], measured_full=[n_ for n_, e, a, s in rows if s == "measured"], circuit_by_software_score=circ, ratio_to_bases=r)
FLOORS = {th: floor(th) for th in (0.86, 0.90, 0.93)}
# ---- break-even occupancy: the time at which the circuit's energy per correct result equals a chip's
def e_of_t(t, human=False): return circuit(t=t, human=human)["uJ"]
def t_star(chip_pc, human=False):
    b = circuit(human=human); return (chip_pc * b["q"] - b["uJ_events"]) / b["uW_bg"]
BREAK = {n_: dict(per_correct=e, rodent_s=t_star(e), human_s=t_star(e, True)) for n_, e, a, s in chips_pc if n_ in ("BinarEye, 28 nm", "Bankman et al., 28 nm", "Marsellus, 22 nm, 0.5 V")}
LINE = dict(rodent=[base_r["uJ_events"], base_r["uW_bg"]], human=[base_h["uJ_events"], base_h["uW_bg"]])   # E(T) = (a + b T)/q, uJ
# ---- service schedules: an always-ready circuit pays its background power between images
def always_ready(rate, human=False):
    b = circuit(human=human); return b["uJ_events"] + b["uW_bg"] / rate      # uJ per image at `rate` images per second
RATES = {"sustained: one image per 150 ms": 1/T0, "one image per second": 1.0, "one image per minute": 1/60.0}
SERVICE = {k_: dict(rodent_uJ=always_ready(r), human_uJ=always_ready(r, True)) for k_, r in RATES.items()}
CHIP_SERVICE = {"TrueNorth, spiking": dict(fps=1249, active_mW=204.4), "Marsellus, 22 nm, 0.5 V": dict(fps=1000, active_mW=12.0)}
for k_, v in CHIP_SERVICE.items():
    v["uJ_at_rate"] = 1e3 * v["active_mW"] / v["fps"]
    v["left_running_uJ"] = {name: 1e3 * v["active_mW"] / r for name, r in RATES.items()}
# ---- whole organ at the measured behavioural window, and the out-of-scope test of the level statement
OOS = None
if H10:
    jb = H10["le10s"]["J_per_correct"]
    OOS = dict(J_per_correct=jb, J_all=H10["all"]["J_per_correct"], psi_measured=[min(meas_pc)*1e-6/jb, max(meas_pc)*1e-6/jb],
               decades=[math.log10(min(meas_pc)*1e-6/jb), math.log10(max(meas_pc)*1e-6/jb)], organ_over_chips=[jb/(max(meas_pc)*1e-6), jb/(min(meas_pc)*1e-6)])
N = dict(J_per_ATP=J, ATP_rest=ATP_REST, ATP_AP=ATP_AP, ATP_bouton=ATP_BOUTON, ATP_spike_allin=ATP_SPIKE_ALLIN, harris_allin=HARRIS_ALLIN, ATP_event=ATP_EVENT,
    ATP_house=ATP_HOUSE, ATP_bg=ATP_REST+ATP_HOUSE, harris_bg=HARRIS_BG, fJ_event=ATP_EVENT*J*1e15, fJ_release=ATP_VESICLE*J*1e15, fJ_bouton=ATP_BOUTON*J*1e15, pJ_spike=ATP_AP*J*1e12,
    pW_rest=ATP_REST*J*1e12, pW_house=ATP_HOUSE*J*1e12, pW_bg=(ATP_REST+ATP_HOUSE)*J*1e12, H_event=H_EVENT, H_rest=H_REST,
    nW_price_4Hz=W_PRICE_4HZ*1e9, nW_cortex=W_CORTEX*1e9, nW_brain=W_BRAIN*1e9, price_over_cortex=W_PRICE_4HZ/W_CORTEX,
    layers=LAYERS, conv_units=CONV_UNITS, neurons=NEUR, connections=CONN, connections_in_image=CONN_IN, weights=WEIGHTS, input_units=INPUT_UNITS, v28=V28,
    fanout_mean=CONN/NEUR, neuron_fraction=NEUR/8.6e10, deliveries=D0, deliveries_in_image=deliveries(in_image=True), deliveries_input_full=deliveries(input_full=True),
    deliveries_pooled_indep=deliveries(pooled="indep"), deliveries_pooled_disjoint=deliveries(pooled="disjoint"), pooled_links=sum(L["links"] for L in LAYERS if L["source"] == "pooled"),
    deliveries_bounds=[deliveries_bound(False)/D_UNIFORM, deliveries_bound(True)/D_UNIFORM], spikes=SPIKES0,
    d_in_image_shift_uJ=base_r["uJ"] - circuit(d=deliveries(in_image=True))["uJ"],
    base_rodent=base_r, base_human=base_h, low=low, high=high, stress=stress, scen=[(a, kw, c, n_) for a, kw, c, n_ in scen],
    per_spike_rule=circuit(ap_rule="spike"), sens=[(a, b, c) for a, b, c in SENS], topdown_uJ=topdown, organ_150_J=organ_150_J, ventral_mJ=ventral_mJ,
    chips=CHIPS, chips_per_correct=chips_pc, binary_pc=[min(bin_pc), max(bin_pc)], measured_pc=[min(meas_pc), max(meas_pc)], truenorth_uJ=CHIPS[5][1], truenorth_pc=tn_pc,
    silicon_adds_uJ=SILICON_ADDS_uJ, ratio=ratio_all, ratio_measured=ratio_measured, ratio_bases=ratio_bases, ratio_decades=[math.log10(ratio_all[0]), math.log10(ratio_all[1])],
    floors=FLOORS, breakeven=BREAK, line=LINE, service=SERVICE, chip_service=CHIP_SERVICE, rates=RATES, cifar10h=H10, out_of_scope=OOS,
    nW_circuit_neuron=base_r["uJ_image"]*1e-6/T0/NEUR*1e9, nW_brain_mean=BRAIN_W/8.6e10*1e9,
    organ_over_circuit_150=organ_150_J/(base_r["uJ_image"]*1e-6), ventral_over_circuit=VENTRAL_W*T0/(base_r["uJ_image"]*1e-6),
    gap150=[organ_150_J/14.4e-6, organ_150_J/1.3e-6, organ_150_J/(CHIPS[5][1]*1e-6)], t0=T0, f0=F0)
if __name__ == "__main__":
    json.dump(N, open("numbers_v29.json", "w"), indent=1, default=str)
    P = lambda *a: print(*a)
    P("units", NEUR, "conv", CONV_UNITS, "links", CONN, "in-image", CONN_IN, "weights", WEIGHTS, "v28 diff", NEUR-V28["neurons"], CONN-V28["connections"])
    P("deliveries M", D0/1e6, deliveries(in_image=True)/1e6, "input full", deliveries(input_full=True)/1e6, "pooled indep/disjoint", deliveries(pooled="indep")/1e6, deliveries(pooled="disjoint")/1e6, "bounds", N["deliveries_bounds"])
    P("prices: fJ event", N["fJ_event"], "fJ release", N["fJ_release"], "fJ bouton", N["fJ_bouton"], "pJ spike", N["pJ_spike"], "pW bg", N["pW_bg"], "allin", ATP_SPIKE_ALLIN, "bg", ATP_REST+ATP_HOUSE, HARRIS_BG)
    for k_ in ("base_rodent", "base_human", "low", "high", "stress", "per_spike_rule"):
        b = N[k_]; P(k_, {x: round(b[x], 3) for x in ("uJ_bg", "uJ_rest", "uJ_house", "uJ_axon", "uJ_release", "uJ_events", "uJ_image", "uJ", "uW_bg", "share_bg")})
    for a, kw, c_, n_ in scen: P("SCEN", a, kw, round(c_["uJ_image"], 1), round(c_["uJ"], 1), n_)
    for a, b, c_ in SENS: P("SENS", a, round(b, 2), round(c_, 2))
    P("topdown", topdown, "d shift", N["d_in_image_shift_uJ"])
    P("chips pc", [(n_, round(e, 2), a, s) for n_, e, a, s in chips_pc]); P("adds", SILICON_ADDS_uJ)
    P("ratio all", ratio_all, N["ratio_decades"], "measured", ratio_measured, "bases", ratio_bases)
    for th, v in FLOORS.items(): P("FLOOR", th, v)
    P("break-even", BREAK, LINE); P("service", SERVICE); P("chip service", CHIP_SERVICE)
    P("out of scope", OOS); P("organ/circuit", N["organ_over_circuit_150"], 1/N["neuron_fraction"], N["ventral_over_circuit"], N["nW_circuit_neuron"], N["nW_brain_mean"], N["gap150"])
