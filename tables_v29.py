"""Checks every printed number of the intrinsic comparison in v29 (Section 7, Appendix H and the sentences that carry
them) against intrinsic_estimate.py and cifar10h_window.json, and the positioning. Supersedes tables_v28.py."""
import sys, re, json
import intrinsic_estimate as E
N = E.N; t = open(sys.argv[1]).read()
a = t.index("\\section{An Anecdotal Intrinsic Comparison on a Simple Task}"); b = t.index("\\section{What the Comparison Means"); assert a < b
s = t[a:b]; h = t[t.index("\\section{Circuit ledger, price list and sensitivities"):t.index("\\begin{thebibliography}")]; sh = s + h
def has(x, w=None):
    assert x in (sh if w is None else w), "MISSING: " + x
r = lambda v, d: f"{v:.{d}f}"
c = lambda n: f"{n:,}".replace(",", "{,}")
# ---- price list
assert r(N["J_per_ATP"]*1e19, 2) == "1.49" and abs(N["ATP_rest"]-4.44e8) < 1 and N["ATP_AP"] == 1.2e8 and r(N["ATP_house"]/1e8, 1) == "7.4" and r(N["ATP_bg"]/1e9, 2) == "1.18" and r(N["harris_bg"]/1e9, 1) == "1.2"
assert r((N["harris_allin"] - 2000*1.64e5)/1e8, 1) == "1.2" and r(N["ATP_bouton"]/1e4, 1) == "1.5"
for x in ["$1.49\\times10^{-19}$\\,J per ATP", "$4.44\\times10^{8}$ ATP per second", "$1.2\\times10^{8}$ ATP", "$7.4\\times10^{8}$ ATP per second per neuron", "$1.18\\times10^{9}$ ATP per second", "$1.5\\times10^{4}$ ATP", "$1.64\\times10^{5}$ ATP"]: has(x)
assert (round(N["fJ_event"]), round(N["fJ_release"]), r(N["fJ_bouton"], 1), round(N["pJ_spike"]), round(N["pW_bg"])) == (33, 24, "2.2", 18, 176)
for x in ["& 24\\,fJ &", "& 2.2\\,fJ &", "& 18\\,pJ &", "& 33\\,fJ &", "& 176\\,pW &", "costs 176\\,pW", "A release costs 24\\,fJ and a bouton traversed 2.2\\,fJ, so a delivery with its share of the axon costs 33\\,fJ"]: has(x)
assert r(N["H_event"], 1) == "3.3" and r(N["H_rest"], 1) == "2.6"; has("3.3 times"); has("2.6 times")
# ---- the network and its ledger
assert (N["conv_units"], N["neurons"], N["connections"], N["connections_in_image"], N["weights"], N["input_units"]) == (276480, 277002, 313463808, 247576320, 14977728, 3072)
assert N["neurons"] - N["v28"]["neurons"] == 512 and N["connections"] - N["v28"]["connections"] == 262144
for x in ["276{,}480 convolution outputs, the 512 dense units and the 10 readouts, 277{,}002 units", "313 million connections", "248 million", "3.2 millionths", c(313463808), c(247576320), "14{,}977{,}728 distinct weights",
          "276{,}490 neurons and 313{,}201{,}664 connections", "512 units and its 262{,}144 links", "3{,}072 input cells"]: has(x)
assert r(N["neuron_fraction"]*1e6, 1) == "3.2"
for L in N["layers"]: has(f"{L['name']} & "); has(c(L["units"]) + " & " + c(L["links"]) + " & " + c(L["links_in"]))
has("Total & & & 277{,}002 & 313{,}463{,}808 & 247{,}576{,}320")
assert max(L["fanout"] for L in N["layers"]) == 4608 and min(L["fanout"] for L in N["layers"] if L["fanout"]) == 10; has("between 10 and 4{,}608 outgoing connections")
D = lambda k: N[k]/1e6
assert (r(D("deliveries"), 1), r(D("deliveries_in_image"), 1), r(D("deliveries_input_full"), 1), r(D("deliveries_pooled_indep"), 1), round(D("deliveries_pooled_disjoint"))) == ("62.7", "49.5", "64.1", "88.6", 102)
for x in ["& 62.7 million\\\\", "& 49.5 million\\\\", "& 64.1 million\\\\", "& 88.6 million\\\\", "& 102 million\\\\", "63 million deliveries per image from 55{,}400 spikes", "in-image taps only give 50 million", "64 million; and pooled sources", "89 to 102 million"]: has(x)
assert round(N["spikes"], -2) == 55400 and (r(N["deliveries_bounds"][0], 2), r(N["deliveries_bounds"][1], 2)) == ("0.25", "2.75"); has("0.25 or 2.75 times as many"); has("the correct bounds are 0.25 and 2.75")
assert r(N["d_in_image_shift_uJ"], 2) == "0.47"; has("by 0.47\\,$\\mu$J per correct classification")
# ---- base cases
br, bh, ps = N["base_rodent"], N["base_human"], N["per_spike_rule"]
assert (r(br["uJ_bg"], 2), r(br["uJ_release"], 2), r(br["uJ_axon"], 2), r(br["uJ_image"], 2), r(br["uJ"], 1), r(br["uJ_events"], 2), r(br["uW_bg"], 1)) == ("7.33", "1.53", "0.56", "9.42", "10.1", "2.09", "48.8")
assert (r(br["uJ_rest"], 1), r(br["uJ_house"], 1), round(100*br["share_bg"]), round(100*bh["share_bg"]), round(br["uJ_image"]/0.15), round(br["boutons"]/1e6)) == ("2.7", "4.6", 78, 74, 63, 251)
for x in ["cost 7.3\\,$\\mu$J", "The events of one image cost 2.1\\,$\\mu$J", "78\\% of the 9.4\\,$\\mu$J per image, and 74\\% under human prices", "9.4\\,$\\mu$J per image: 1.5\\,$\\mu$J on releases, 0.6\\,$\\mu$J on the axon, 2.7\\,$\\mu$J on resting potentials and 4.6\\,$\\mu$J on housekeeping",
          "63\\,$\\mu$W", "that is 10\\,$\\mu$J per correct classification", "251 million boutons traversed", "& 7.33\\,$\\mu$J\\\\", "& 1.53\\,$\\mu$J\\\\", "& 0.56\\,$\\mu$J\\\\", "& & & 9.42\\,$\\mu$J\\\\"]: has(x)
assert (round(bh["uJ_image"]), round(bh["uJ"]), r(bh["uJ_events"], 2), round(bh["uW_bg"])) == (26, 28, "6.90", 129); has("26\\,$\\mu$J per image and 28\\,$\\mu$J per correct classification")
assert (r(ps["uJ_axon"], 2), r(ps["uJ_image"], 2), r(ps["uJ"]/br["uJ"], 2)) == ("0.99", "9.85", "1.05"); has("& 0.99\\,$\\mu$J\\\\"); has("& & & 9.85\\,$\\mu$J\\\\"); has("raises the rodent base by a factor of 1.05")
has("$(2.09+48.8\\,T)/0.9327$ at rodent prices and $(6.90+129\\,T)/0.9327$ at human prices"); has("$E_{\\mathrm{ev}}=2.09\\,\\mu$J and $P_0=48.8\\,\\mu$W; at human prices they are 6.90\\,$\\mu$J and 129\\,$\\mu$W")
# ---- scenarios and sensitivities
sc = {lab: cc for lab, kw, cc, note in N["scen"]}; v = list(sc.values())
got = [(r(x["uJ_image"], 1), r(x["uJ"], 1)) for x in v]
assert got[0] == ("7.0", "7.5") and got[1] == ("9.4", "10.1") and (round(v[2]["uJ_image"]), round(v[2]["uJ"])) == (26, 28) and (round(v[3]["uJ_image"]), round(v[3]["uJ"])) == (89, 96)
assert (round(v[4]["uJ_image"], -1), round(v[4]["uJ"], -1), round(v[5]["uJ_image"], -1), round(v[5]["uJ"], -1)) == (290, 310, 590, 630)
for x in ["& 7.0\\,$\\mu$J & 7.5\\,$\\mu$J &", "& 9.4\\,$\\mu$J & 10\\,$\\mu$J &", "& 26\\,$\\mu$J & 28\\,$\\mu$J &", "& 89\\,$\\mu$J & 96\\,$\\mu$J &", "& 290\\,$\\mu$J & 310\\,$\\mu$J &", "& 590\\,$\\mu$J & 630\\,$\\mu$J &",
          "The low scenario is 7.5\\,$\\mu$J", "The high scenario is 310\\,$\\mu$J", "it is 630\\,$\\mu$J", "would cost 96\\,$\\mu$J per correct classification at rodent prices", "7.0 to 290\\,$\\mu$J & 7.5 to 310\\,$\\mu$J"]: has(x)
assert 38 < N["high"]["uJ"]/N["low"]["uJ"] < 45; has("span a factor of forty")
S = {a_: (lo, hi) for a_, lo, hi in N["sens"]}
g = lambda k: S[[x for x in S if x.startswith(k)][0]]
assert r(g("Occupied for one second")[0], 1) == "5.4" and r(g("Occupied for 480")[0], 1) == "2.7" and r(g("Human prices")[0], 1) == "2.8"
assert (r(g("5 to 20 release sites")[0], 1), r(g("5 to 20 release sites")[1], 1)) == ("1.9", "5.2") and (r(g("5 to 20 vesicles")[0], 1), r(g("5 to 20 vesicles")[1], 1)) == ("1.7", "4.1")
assert (r(g("Separate")[0], 1), r(g("Separate")[1], 1)) == ("1.5", "2.0") and r(g("Price list")[0], 1) == "1.6" and r(g("Axon charged")[0], 2) == "1.05"
assert (r(min(g("Deliveries")[0], g("All spikes")[0]), 2), r(max(g("Deliveries")[1], g("All spikes")[1]), 2)) == ("0.83", "1.39"); has("by factors of 0.83 to 1.39")
for x in ["multiplies the rodent base by 5.4", "by 2.7. Human prices multiply it by 2.8", "multiply the base by 1.9 to 5.2", "multiply it by 1.7 to 4.1", "by 1.5 to 2.0", "& Vesicles released and boutons traversed & 1.9\\\\", "& Vesicles released & 1.7\\\\", "everything & 5.0\\\\"]: has(x)
assert r(E.circuit(repl=5)["uJ"]/br["uJ"], 1) == "5.0"
assert r(0.75**4, 2) == "0.32" and r((4*0.25*0.75)**0.5, 2) == "0.87"; has("varies by 87\\% of its mean")
# ---- the check on the total, and the identity
assert (r(N["nW_price_4Hz"], 2), r(N["nW_cortex"], 2), r(1/N["price_over_cortex"], 1)) == ("0.44", "0.72", "1.6"); has("0.44\\,nW per neuron"); has("0.72\\,nW"); has("The price list is 1.6 times low.")
td = N["topdown_uJ"]; assert (round(td[0]), round(td[1]), round(td[2]), round(td[0]/0.9327), round(td[2]/0.9327)) == (12, 30, 40, 12, 42)
has("gives 12\\,$\\mu$J per image at the mean rate of the whole brain, 30\\,$\\mu$J at that of cortex and 40\\,$\\mu$J"); has("12 to 40\\,$\\mu$J & 12 to 42\\,$\\mu$J")
assert (r(td[0]/br["uJ_image"], 1), r(td[2]/br["uJ_image"], 1)) == ("1.2", "4.2") and td[0] < bh["uJ_image"] < td[2]; has("1.2 to 4.2 times below")
assert (r(N["nW_circuit_neuron"], 2), r(N["nW_brain_mean"], 2)) == ("0.23", "0.23") and round(N["organ_over_circuit_150"], -4) == 320000 and round(1/N["neuron_fraction"], -4) == 310000
has("is 320{,}000, and the ratio of neuron counts is 310{,}000"); assert round(N["ventral_over_circuit"], -3) == 8000; has("75\\,mJ per presentation of 150\\,ms and about 8{,}000 times")
# ---- machine side, ratios, floors, break-even, service
pc = {n_: e for n_, e, a_, st in N["chips_per_correct"]}
assert [r(e, 1) for e in pc.values()] == ["1.5", "8.0", "4.4", "16.7", "6.0", "196.2", "13.0", "21.7"]
for x in ["164\\,$\\mu$J & 196\\,$\\mu$J", "14.4\\,$\\mu$J & 16.7\\,$\\mu$J", "3.8\\,$\\mu$J & 4.4\\,$\\mu$J", "5.2\\,$\\mu$J & 6.0\\,$\\mu$J", "1.3\\,$\\mu$J & 1.5\\,$\\mu$J", "7.3\\,$\\mu$J & 8.0\\,$\\mu$J", "12 and 20\\,$\\mu$J & 13 and 22\\,$\\mu$J", "& 1.9\\,$\\mu$J & not comparable"]: has(x)
assert r(N["truenorth_uJ"], 0) == "164" and r(N["silicon_adds_uJ"], 1) == "1.9"
assert (r(N["ratio"][0], 3), round(N["ratio"][1]), r(-N["ratio_decades"][0], 1), r(N["ratio_decades"][1], 1), r(N["ratio_measured"][0], 3), r(N["ratio_bases"][0], 2), r(N["ratio_bases"][1], 1)) == ("0.005", 26, "2.3", "1.4", "0.014", "0.05", "1.7")
has("runs from 0.005 to 26, which is 2.3 decades below one and 1.4 above; with measured chips alone it runs from 0.014 to 26"); has("the ratio is 0.05 to 1.7")
has("runs from 0.005 to 26, which is 2.3 decades below one and 1.4 above", t[b:])
F = N["floors"]
assert [n_ for n_ in F[0.86]["measured_full"]] == ["Bankman et al., 28 nm", "BinarEye, 28 nm"] and F[0.90]["measured_full"] == [] and F[0.93]["machine"] == []
assert (r(F[0.86]["ratio_to_bases"][0], 2), r(F[0.86]["ratio_to_bases"][1], 1), r(F[0.90]["ratio_to_bases"][0], 2), r(F[0.90]["ratio_to_bases"][1], 1)) == ("0.05", "2.1", "0.28", "2.1")
for x in ["86\\% & 4.4 and 16.7 & 13 and 22 & 1.5, 6.0 and 8.0 & 0.05 to 2.1\\\\", "90\\% & none & 13 and 22 & 8.0 & 0.28 to 2.1\\\\", "93\\% & none & none & none & undefined\\\\", "a ratio of machine to circuit of 0.28 to 2.1", "At 93\\% no machine row remains"]: has(x)
BE = N["breakeven"]; ms = lambda x: round(1000*x)
assert (ms(BE["BinarEye, 28 nm"]["rodent_s"]), ms(BE["BinarEye, 28 nm"]["human_s"]), ms(BE["Marsellus, 22 nm, 0.5 V"]["rodent_s"]), ms(BE["Marsellus, 22 nm, 0.5 V"]["human_s"]), ms(BE["Bankman et al., 28 nm"]["rodent_s"])) == (277, 68, 206, 41, 42) and BE["Bankman et al., 28 nm"]["human_s"] < 0
for x in ["at 277\\,ms or at 68\\,ms", "at 206\\,ms or at 41\\,ms", "it is 277\\,ms and 68\\,ms", "206\\,ms and 41\\,ms", "it is 42\\,ms at rodent prices", "at 277\\,ms under rodent prices and at 68\\,ms under human prices"]: has(x)
SV = N["service"]; v1, v2, v3 = SV["sustained: one image per 150 ms"], SV["one image per second"], SV["one image per minute"]
assert (r(v1["rodent_uJ"], 1), round(v2["rodent_uJ"]), r(v3["rodent_uJ"]/1e3, 1), round(v1["human_uJ"]), round(v2["human_uJ"]), r(v3["human_uJ"]/1e3, 1)) == ("9.4", 51, "2.9", 26, 136, "7.7")
has("& 9.4\\,$\\mu$J & 51\\,$\\mu$J & 2.9\\,mJ\\\\"); has("& 26\\,$\\mu$J & 136\\,$\\mu$J & 7.7\\,mJ\\\\"); has("at one image per second 51\\,$\\mu$J, and at one per minute 2.9\\,mJ")
CS = N["chip_service"]; tn, ma = CS["TrueNorth, spiking"]["left_running_uJ"], CS["Marsellus, 22 nm, 0.5 V"]["left_running_uJ"]
assert [round(x/1e3) for x in tn.values()][:2] == [31, 204] and round(list(tn.values())[2]/1e6) == 12 and [r(x/1e3, 1) for x in ma.values()][:2] == ["1.8", "12.0"] and r(list(ma.values())[2]/1e6, 2) == "0.72"
has("164\\,$\\mu$J to 31\\,mJ & 164\\,$\\mu$J to 204\\,mJ & 164\\,$\\mu$J to 12\\,J"); has("12\\,$\\mu$J to 1.8\\,mJ & 12\\,$\\mu$J to 12\\,mJ & 12\\,$\\mu$J to 0.72\\,J"); has("would spend 204\\,mJ per image at one image per second")
# ---- the behavioural window
H = json.load(open("cifar10h_window.json")); A, K = H["all"], H["le10s"]
assert (H["annotators"], A["trials"], H["attention_checks_excluded"], H["images"]) == (2571, 514200, 25710, 10000)
assert (r(100*A["accuracy"], 1), r(A["median_s"], 2), r(A["mean_s"], 2), r(A["J_per_correct"], 1), r(100*H["share_over_10s"], 2), r(K["mean_s"], 2), r(100*K["accuracy"], 1), r(K["J_per_correct"], 1)) == ("94.9", "1.48", "1.94", "40.8", "0.66", "1.79", "95.1", "37.6")
assert [r(x, 1) for x in K["J_per_correct_ci95"]] == ["37.2", "37.9"] and (r(H["fast_quartile"]["J_per_correct"], 1), r(100*H["fast_quartile"]["accuracy"], 1)) == ("28.8", "94.4") and H["max_s"] > 7200
assert [r(H["participant_median_s"][i], 2) for i in (0, 2, 4)] == ["1.10", "1.45", "2.11"] and round(20*K["mean_s"]) == 36 and round(K["mean_s"]/0.15) == 12
for x in ["In 514{,}200 timed decisions by 2{,}571 people, accuracy is 94.9\\%", "the median response takes 1.48\\,s and the mean 1.94\\,s", "is 41\\,J per correct classification", "Excluding the 0.66\\% of trials longer than 10\\,s", "it is 37.6\\,J, with a 95\\% interval of 37.2 to 37.9\\,J",
          "2{,}571 participants and 539{,}910 trials", "25{,}710 attention checks", "which at 20\\,W is 40.8\\,J", "the mean is 1.79\\,s, accuracy 95.1\\%, and the value 37.6\\,J", "it is 28.8\\,J at 94.4\\%", "1.45\\,s and its 5th and 95th percentiles are 1.10 and 2.11\\,s", "& 95.1\\% & 36\\,J & 38\\,J\\\\", "twelve times longer"]: has(x)
O = N["out_of_scope"]
assert 1.5e5 < O["organ_over_chips"][0] < 2.5e5 and 8.5e6 <= O["organ_over_chips"][1] < 9.5e6 and 1e-7 <= O["psi_measured"][0] < 1.5e-7 and 4.5e-6 < O["psi_measured"][1] < 5.5e-6 and -7 < O["decades"][0] < O["decades"][1] < -5
has("$2\\times10^{5}$ to $9\\times10^{6}$ times the measured chips"); has("a ratio of $1\\times10^{-7}$ to $5\\times10^{-6}$", t[b:]); has("five to seven decades in the machine's favor", t[b:])
assert r(1.5/0.25, 0) == "6" and r(50/0.20, 0) == "250"; has("is 6 to 250 times as much", t)
# ---- positioning, subject of the claim, carriers
has("Everything before this section is extensional"); has("It is an anecdote, and an estimate: one simple task, one published network, two price lists, and no observation of a brain.")
has("It does not locate the energy that a person uses to identify the image."); has("The conjecture of Section~\\ref{sec:conjecture} does not rest on it."); has("\\emph{The question the section leaves open.}")
has("\\emph{A prediction in place of a price of generality.}"); has("when $g(k)<k$"); has("cannot be assigned to generality alone")
for bad in ["level part", "ordering part", "the band"]: assert bad not in s, "conjecture term used before the conjecture: " + bad
assert s.count("\\begin{figure}") == 1 and s.count("\\begin{table}") == 2, "Section 7 keeps one figure, the result table and the prior-work table"
ab = t[t.index("\\begin{abstract}"):t.index("\\end{abstract}")]
for x in ["This evidence is extensional", "nothing below rests on it", "one anecdotal intrinsic comparison on a simple task, as an estimate", "about 10 or 28\\,$\\mu$J per correct classification under rodent or human component prices", "if the accuracy of the software network is preserved",
          "not the energy a person uses to identify the image", "The overlap identifies the next measurement", "Intrinsic comparison of more complex tasks is future work."]: has(x, ab)
intro = t[t.index("\\section{Introduction}"):t.index("\\section{Why existing comparisons")]
for x in ["One intrinsic comparison, offered as an anecdote.", "That finding is extensional", "about 10 or 28\\,$\\mu$J", "78\\% of the first is the charge for keeping the chosen neurons available", "38\\,J per correct classification", "4.4 to 196\\,$\\mu$J", "The conjecture that follows does not rest on it",
          "One intrinsic comparison on a simple task, as an anecdote.", "514{,}200 timed decisions"]: has(x, intro)
con = t[t.index("\\section{Conclusion}"):t.index("\\paragraph{Code and data.}")]
for x in ["\\paragraph{Future work.}", "Those comparisons are extensional.", "\\emph{First, reproduce one circuit.}", "\\emph{Second, match a physical machine.}", "\\emph{Third, extend to CIFAR-100 before language.}", "$\\Psi_i = p_m^{\\top}x_i\\,/\\,p_b^{\\top}x_i$", "is not evidence for it",
          "outside 0.01 to 100", "would not by itself establish a global optimum", "38\\,J per correct decision"]: has(x, con)
has("\\emph{Boundary and scope.} The conjecture is stated in extensional form.", t); has("a rule of eligibility that is applied before a ratio is seen", t); has("\\emph{What the forecast does not claim.}", t); has("It cannot by itself establish a global one.", t)
has("at 7.5 to 310\\,$\\mu$J over selected scenarios", t)
for bad in ["five orders", "Realization C", "0.17\\,mJ", "extrinsic", "Future Work: Testing", "measured on silicon chips", "points the same way", "golmohammadi", "constant by construction", "0.60 or 1.30", "276{,}490 neurons and 313 million", "built as well", "80\\,mJ"]: assert bad not in t, bad
assert not re.search("sur" + "vey", t, re.I)
assert ab.index("This evidence is extensional") < ab.index("Second, we conjecture")
assert intro.index("One intrinsic comparison, offered as an anecdote.") < intro.index("Second, comparability invites a conjecture")
assert intro.index("One intrinsic comparison on a simple task, as an anecdote.") < intro.index("A conjecture about intelligence as realized by neural networks:")
assert con.index("Those comparisons are extensional.") < con.index("The nearness of the two on scored work may not be a coincidence.")
has("\\emph{What the intrinsic anecdote implies.}", t[b:])
print("ALL V29 CHECKS PASS")
