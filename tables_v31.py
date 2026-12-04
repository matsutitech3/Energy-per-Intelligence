"""Checks the printed numbers of Section 8.2.6 (v31) against label_information.py and cifar10h_information.json,
the break-even arrival rate of Section 7.4, and the withdrawals asked for by the review of v30. Supersedes tables_v30.py."""
import sys, re, math
import label_information as S
t = open(sys.argv[1]).read()
a = t.index("\\subsubsection{Theoretical underpinning: what is learned, what is delivered and what is charged}"); b = t.index("\\subsubsection{The strongest objection of each field}"); s = t[a:b]
def has(x, w=None): assert x in (s if w is None else w), "MISSING: " + x
f1 = lambda v: f"{v:.1f}"
R = S.ROWS; u = 1e6
assert f"{S.OUT['thermal_300']*1e21:.1f}" == "2.9"; has("$2.9\\times10^{-21}$\\,J at 300\\,K")
# two-sided bounds, every solver
assert (f1(R[0]["lo"]*u), f1(R[0]["hi"]*u), f1(R[1]["lo"]*u), f1(R[1]["hi"]*u)) == ("2.8", "3.4", "7.9", "9.5"); has("spends 2.8 to 3.4\\,$\\mu$J per bit of label information at rodent prices and 7.9 to 9.5\\,$\\mu$J at human prices")
assert (f1(R[2]["lo"]*u), f1(R[2]["hi"]*u), f1(R[3]["lo"]*u), f1(R[3]["hi"]*u), f"{R[4]['lo']*u:.0f}", f"{R[4]['hi']*u:.0f}", f1(R[5]["lo"]*u), f1(R[5]["hi"]*u)) == ("1.1", "1.7", "4.3", "6.3", "49", "76", "3.6", "4.5")
has("The measured chips spend 1.1 to 1.7, 4.3 to 6.3 and 49 to 76\\,$\\mu$J, and the chip with a partial boundary 3.6 to 4.5\\,$\\mu$J")
P = R[6]; H = S.HI
assert (f1(P["lo"]), f1(P["hi"]), f"{P['I']:.2f}", f"{P['I_ci'][0]:.2f}", f"{P['I_ci'][1]:.2f}", f1(P["J_per_bit"]), f1(P["J_per_bit_ci"][0]), f1(P["J_per_bit_ci"][1])) == ("10.7", "12.4", "2.93", "2.91", "2.95", "12.2", "12.0", "12.3")
has("spends 10.7 to 12.4\\,J"); has("carries 2.93 bits per decision (95\\% interval 2.91 to 2.95, resampling participants and images), which is 12.2\\,J per bit (12.0 to 12.3)")
assert H["trials"] == 510830 and f"{100*min(H['pooled']['class_share']):.2f}" == "9.96" and f"{100*max(H['pooled']['class_share']):.2f}" == "10.03" and f"{H['pooled']['H_Y']:.4f}" == "3.3219"
has("510{,}830 retained decisions"); has("class shares of 9.96 to 10.03\\% and a label entropy of 3.3219 bits")
for k in ("I", "J_per_bit", "bits_per_s", "q"): assert abs(H["balanced"][k] / H["pooled"][k] - 1) < 5e-4, k
assert (f"{P['L']:.2f}", f"{H['pooled']['mean_s']:.2f}", f"{P['bits_per_s_bounds'][0]:.2f}", f"{P['bits_per_s_bounds'][1]:.2f}", f"{P['bits_per_s']:.2f}", f"{P['bits_per_s_ci'][0]:.2f}", f"{P['bits_per_s_ci'][1]:.2f}") == ("2.88", "1.79", "1.61", "1.86", "1.64", "1.62", "1.67")
has("The person's 2.88 bits at 1.79\\,s is a lower bound of 1.61 bits per second; the entropy ceiling gives 1.86, and the direct estimate is 1.64 (1.62 to 1.67)")
# the robustness result
rb = S.ROBUST
assert (f"{rb[0.90]['L']:.2f}", f"{S.CEIL:.2f}", f"{rb[0.90]['per_bit']:.2f}", f"{rb[0.90]['per_correct']:.2f}", f"{rb[0.86]['per_bit']:.2f}", f"{rb[0.93]['per_bit']:.2f}") == ("2.54", "3.32", "1.31", "1.11", "1.45", "1.21")
has("rises from 2.54 bits at $q=0.90$ to $\\log_2 10=3.32$ bits at $q=1$"); has("multiplies it by a factor between $1/1.31$ and 1.31.}"); has("by a factor between 0.90 and 1.11"); has("the first factor is 1.45 and 1.21")
for q in (0.90, 0.95, 0.99, 0.999): assert S.L(q) >= S.L(0.90) - 1e-12 and S.L(q) <= S.CEIL
f90 = S.OUT["floor90"]; assert (f"{f90['per_image'][0]:.2f}", f1(f90["per_image"][1]), f"{f90['per_bit'][0]:.2f}", f1(f90["per_bit"][1])) == ("0.28", "2.1", "0.23", "2.6"); has("is 0.28 to 2.1 per image and 0.23 to 2.6 per bit")
# AIME, its own convention
A = S.AIME
assert (f"{A['payload_bits']:.2f}", f1(A["pool_bits"]), round(A["student_J_per_bit"][0]), round(A["student_J_per_bit"][1]), round(A["machine_J_per_bit"][0]), round(A["machine_J_per_bit"][1]), f"{A['counterexample']['excess']:.2f}") == ("9.97", "5.9", 1445, 1806, 542, 18062, "0.25")
for x in ["$\\log_2 1000=9.97$ bits", "& 4 to 5\\,Wh & 1{,}445 to 1{,}806\\,J\\\\", "& 1.5 to 50\\,Wh & 542 to 18{,}062\\,J\\\\", "the credited-payload figure is 25\\% higher", "$\\log_2 60=5.9$ bits", "It is not a bound on $e/I(Y;\\hat Y)$"]: has(x)
# event prices as prices
E = {e["label"]: e for e in S.events}
def sci(v): e = math.floor(math.log10(v)); return (round(v / 10**e), e)
assert [round(e["J"]*1e15, 1) for e in S.events] == [24.4, 2.2, 30.0] and [sci(e["thermal_units"]) for e in S.events] == [(8, 6), (8, 5), (1, 7)]
has("24\\,fJ for a vesicle released, 2.2\\,fJ for a bouton traversed and 30\\,fJ for an 8-bit addition at 45\\,nm"); has("they are $8\\times10^{6}$ and $8\\times10^{5}$ at 310\\,K and $1\\times10^{7}$ at 300\\,K")
# the worked value of the theory
py = S.OUT["pythia"]; assert f"{py['bits_per_token']:.2f}" == "0.45" and f"{py['bits_per_J']:.2f}" == "0.10"; has("0.10 bits per joule: a code-length improvement of 0.45 bits per token"); has("$4.4\\times10^{9}$\\,J")
for x in ["Q_{\\mathrm{diss}} \\;\\ge\\; k_BT\\ln2\\,\\Delta I \\;-\\; T\\,\\Delta S_{\\mathrm{sys}}", "The bound concerns learning.", "A frozen model can label a stream accurately", "That is a conditional yardstick. The corollary is a result for learning.",
          "It supports neither part of the conjecture, and we draw no support from it.", "an accounting analogy", "does not establish a closed reset cycle", "assigns no cause to the spread", "Imagine two balanced ten-class benchmarks",
          "supports no inference about the substrates", "that factorization is not identifiable", "can human effort predict machine energy when two problems carry the same number of answer bits?", "we set no human value against it",
          "Closest convention in this paper & What remains unmeasured", "\\cite{bennett1973}", "\\cite{cover2006}", "and we do not compare the two"]: has(x)
assert s.index("Imagine two balanced ten-class benchmarks") < s.index("\\emph{Does the unit change the comparison?}") < s.index("\\emph{AIME stays in its own unit.}") < s.index("\\emph{Prices of events are not distances from a minimum.}")
# Section 7.4 and Section 8.2.1
has("\\lambda^{*}=\\frac{P_s\\,[1-g(k)/k]}{[a(k)-1]\\,e_s}", t); has("the general solver is the cheaper one below $\\lambda^{*}$ and the specialists above it", t); has("share one device that is power-gated", t)
Ps, es, g, k, aa = 48.8e-6, 2.09e-6, 3.0, 8, 1.5; lam = Ps*(1-g/k)/((aa-1)*es)
assert abs((es + Ps/lam) - (aa*es + g*Ps/(k*lam))) < 1e-15 and (es + Ps/(lam/2)) > (aa*es + g*Ps/(k*lam/2)) and (es + Ps/(2*lam)) < (aa*es + g*Ps/(k*2*lam))
has("Outside the rule there is one retrospective illustration. It is not a test, because the rule was specified after the case had been seen.", t); has("A prediction is reserved for a prospective case", t); has("it is the illustration recorded there", t)
has("Nor is the optimum in question a thermodynamic one. The forecast concerns the technology in use.", t); has("would join this accounting to the theory of \\cite{takahashi2026}.", t)
for bad in ["common floor", "The floor does not depend on the substrate", "seven orders of magnitude", "$E_s(i)=c_s(i)", "as predicted", "one test outside the domain", "too far above it", "by similar amounts", "1.6 bits per second against",
            "15 to 25 below a result", "at least 1{,}400 to 1{,}800"]: assert bad not in t, bad
ab = t[t.index("\\begin{abstract}"):t.index("\\end{abstract}")]; assert "Landauer" not in ab
print("ALL V31 CHECKS PASS")
