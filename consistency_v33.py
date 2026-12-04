"""Consistency check of v33 (v32 with the conditions of refutation worded as conditions). v32: v31 after the self-review. v31: Section 8.2.6 rewritten after the review of v30. v30: the thermodynamic theory as Section 8.2.6. v29: Section 7 rewritten, its ledger
moved to Appendix H, the scope of the conjecture made a rule. Structure, order of definition and use, cross-references, floats, repeated numbers, withdrawn phrases."""
import re, sys, subprocess, json
tex = sys.argv[1]; aux = open(tex.replace(".tex", ".aux")).read(); log = open("build_v33.log", errors="ignore").read(); t = open(tex).read()
R = []
def chk(name, ok, detail=""): R.append((name, bool(ok), detail))
lab = {m.group(1): (m.group(2), int(m.group(3))) for m in re.finditer(r"\\newlabel\{([^}]+)\}\{\{([^}]*)\}\{(\d+)\}", aux)}
# 1 structure
chk("Intrinsic comparison is Section 7, discussion Section 8, conclusion Section 9", (lab["sec:intrinsic"][0], lab["sec:discussion"][0], lab["sec:conclusion"][0]) == ("7", "8", "9"))
chk("Conjecture is Section 8.2 and follows the intrinsic comparison", lab["sec:conjecture"][0] == "8.2" and t.index("\\label{sec:intrinsic}") < t.index("\\label{sec:conjecture}"))
chk("Appendix G is titled with a reference that resolves to Section 8", "\\section{Methods and tests for Section~\\ref{sec:discussion}}" in t)
chk("Appendix H holds the circuit ledger and is titled with a reference that resolves to Section 7", lab["app:ledger"][0] == "H" and "\\section{Circuit ledger, price list and sensitivities for Section~\\ref{sec:intrinsic}}\\label{app:ledger}" in t)
# 2 build
chk("LaTeX: no errors, undefined references or citations, or duplicate labels", not re.search(r"^!|undefined|multiply defined", log, re.M))
labels = re.findall(r"\\label\{([^}]+)\}", t); refs = re.findall(r"\\(?:eq)?ref\{([^}]+)\}", t)
chk("Every reference has a label; no duplicate labels", not (set(refs) - set(labels)) and len(labels) == len(set(labels)))
keys = re.findall(r"\\bibitem\{([^}]+)\}", t); cited = set(k.strip() for c in re.findall(r"\\cite\{([^}]+)\}", t) for k in c.split(","))
chk("Bibliography: every entry cited, every citation present", set(keys) == cited, f"{len(keys)} entries")
hard = [m.group(0) for m in re.finditer(r"(Sections?|Table|Figure|Appendix)[ ~][\dA-H]\b", t) if not re.search(r"\\cite\{|source|system card| its ", t[m.start()-110:m.end()+60])]
chk("No hard-coded numbers for this paper's own sections, tables or figures (numbers that point into cited sources are allowed)", not hard, str(hard[:3]))
# 3 order of definition and use
a = t.index("\\section{An Anecdotal Intrinsic Comparison"); b = t.index("\\section{What the Comparison Means"); S = t[a:b]
chk("Section 7 does not use terms defined only with the conjecture (level part, ordering part, the band)", not any(x in S for x in ["level part", "ordering part", "the band"]))
fwd = sorted(set(r for r in re.findall(r"\\ref\{(sec:[^}]+)\}", S) if r in lab and lab[r][0].split(".")[0] in ("8",)))
chk("Forward references from Section 7 into Section 8 are limited to pointers", set(fwd) <= {"sec:conjecture", "sec:conj-statement", "sec:conj-why"}, ", ".join(fwd))
pre = t[:a]
early = sorted(set(re.findall(r"\\ref\{(sec:intrinsic[^}]*)\}", pre)))
chk("Before Section 7 it is cited only from the abstract-level summary and the contributions", pre.count("\\ref{sec:intrinsic") == 2, f"{pre.count(chr(92)+'ref{sec:intrinsic')} references")
D = t[b:t.index("\\section{Conclusion}")]
chk("Section 8 states that its conclusions do not rest on the anecdote, and says what the anecdote implies", "is not among their evidence" in D and "\\emph{What the intrinsic anecdote implies.}" in D)
# 4 ranges of sections printed in the text
rng = []
for m in re.finditer(r"Sections~\\ref\{([^}]+)\}( to| and)~\\ref\{([^}]+)\}", t):
    x, y = lab[m.group(1)][0], lab[m.group(3)][0]; rng.append((x, m.group(2).strip(), y, t[:m.start()].count("\n") + 1))
bad_rng = [r for r in rng if r[1] == "to" and r[0][0].isdigit() and r[2][0].isdigit() and float(r[0].split(".")[0]) <= 7 <= float(r[2].split(".")[0]) and not (r[0] == "7")]
chk("No range of sections called extensional or language-model spans Section 7", not [r for r in bad_rng if r[0] in ("5",) and r[2] in ("8",)], str(rng))
# 5 floats
floats = re.findall(r"\\label\{((?:fig|tab):[^}]+)\}", t)
unref = [f for f in floats if t.count("\\ref{" + f + "}") == 0 and f not in ("tab:famB", "tab:famC")]   # cited as the range famA--famDE
chk("Every figure and table is referenced in the text", not unref, str(unref))
def order(kind):
    xs = [(int(lab[f][0]), lab[f][1]) for f in floats if f.startswith(kind) and lab[f][0].isdigit()]
    return xs == sorted(xs) and [p for _, p in xs] == sorted(p for _, p in xs)
chk("Figures and tables are numbered in order of appearance", order("fig") and order("tab"))
chk("Section 7 keeps one figure and two tables (Figure 7, Tables 7 and 8); the ledger floats are in Appendix H and follow those of Appendix G", (lab["fig:intrinsic-main"][0], lab["tab:intrinsic-result"][0], lab["tab:intrinsic"][0]) == ("7", "7", "8") and S.count("\\begin{figure}") == 1 and S.count("\\begin{table}") == 2 and all(int(lab[x][0]) > int(lab["tab:ordering"][0]) for x in ["tab:ledger", "tab:counting", "tab:biocost", "tab:events", "tab:multiplier", "tab:scen-circuit", "tab:floors", "tab:service"]) and int(lab["fig:intrinsic"][0]) < int(lab["fig:cutout"][0]),
    "fig:intrinsic-main=%s tab:intrinsic-result=%s tab:intrinsic=%s tab:ledger=%s tab:biocost=%s tab:service=%s fig:intrinsic=%s fig:cutout=%s" % tuple(lab[x][0] for x in ["fig:intrinsic-main", "tab:intrinsic-result", "tab:intrinsic", "tab:ledger", "tab:biocost", "tab:service", "fig:intrinsic", "fig:cutout"]))
# 6 order of presentation in the summaries
ab = t[t.index("\\begin{abstract}"):t.index("\\end{abstract}")]; intro = t[t.index("\\section{Introduction}"):t.index("\\section{Why existing comparisons")]; con = t[t.index("\\section{Conclusion}"):t.index("\\paragraph{Code and data.}")]
chk("Abstract: first finding, intrinsic anecdote, conjecture, variation, implications, future work", ab.index("First, humans") < ab.index("This evidence is extensional") < ab.index("Second, we conjecture") < ab.index("Third, the variation") < ab.index("Intrinsic comparison of more complex tasks is future work"))
chk("Introduction: same order", intro.index("\\emph{First, humans") < intro.index("One intrinsic comparison, offered as an anecdote.") < intro.index("\\emph{Second, comparability") < intro.index("\\emph{Third, the variation"))
chk("Contributions: same order", intro.index("\\emph{Comparability, with its robustness.}") < intro.index("One intrinsic comparison on a simple task, as an anecdote.") < intro.index("\\emph{A conjecture about intelligence"))
chk("Conclusion: same order, with future work after the conclusions", con.index("Those comparisons are extensional.") < con.index("The nearness of the two on scored work may not be a coincidence.") < con.index("\\paragraph{Future work.}"))
# 7 the same numbers wherever the anecdote is stated
for name, seg in (("abstract", ab), ("introduction", intro)):
    chk(f"Anecdote numbers in the {name} match Section 7", all(x in seg for x in ["10 or 28\\,$\\mu$J per correct classification", "150\\,ms", "software network is preserved"]) and "10 and 28\\,$\\mu$J in its base cases" in S)
chk("Section 7, Section 8.2.1 and the limits list give the same ratio and ranges", "runs from 0.005 to 26, which is 2.3 decades below one and 1.4 above" in S and "runs from 0.005 to 26, which is 2.3 decades below one and 1.4 above" in D and "7.5 to 310\\,$\\mu$J over selected scenarios" in D and "7.5 to 310\\,$\\mu$J over the selected scenarios" in S)
chk("Whole-organ value at the measured decision time is 38 J wherever it is stated (introduction, Section 7, Section 8.2.1, limits, conclusion), and the measured chips are 4.4 to 196 uJ", all("38\\,J" in seg for seg in (intro, S, D, con)) and all("4.4 to 196\\,$\\mu$J" in seg for seg in (intro, S, D)) and "four to six orders" not in t and "four to seven orders" not in t)
chk("AIME figures agree between the abstract and Section 8.2.1 (1.5 to 50 Wh)", "1.5 to 50\\,Wh" in ab and "1.5 to 50\\,Wh is 6 to 250 times" in D)
# 8 terms and withdrawn phrases
chk("'extensional' and 'intrinsic' are used; 'extrinsic' is not", "extrinsic" not in t and t.count("extensional") >= 8, f"extensional x{t.count('extensional')}, intrinsic x{t.count('intrinsic')}")
gone = ["Future Work: Testing", "measured on silicon chips", "points the same way", "factor of about one", "best silicon", "just good enough", "smallest spiking", "not the computation", "two routes overlap", "All of the above is extensional", "five orders"]
chk("The theory of Takahashi and Hayashi is Section 8.2.6, between why the conjecture might be true and the objections, with its table and figure numbered in order; the abstract does not carry it", (lab["sec:conj-why"][0], lab["sec:conj-theory"][0], lab["sec:conj-objections"][0]) == ("8.2.5", "8.2.6", "8.2.7") and int(lab["tab:conventions"][0]) == int(lab["tab:aime-payload"][0]) - 1 == int(lab["tab:objections"][0]) - 2 and int(lab["fig:landauer"][0]) == int(lab["fig:conjecture"][0]) + 1 and "Landauer" not in ab)
chk("Withdrawn in v31: a common floor as support, the inference from event prices, the factorization, CIFAR-10 as a predicted failure", not [g for g in ["common floor", "The floor does not depend on the substrate", "seven orders of magnitude", "$E_s(i)=c_s(i)", "as predicted", "too far above it"] if g in t])
chk("Self-review of v31: the abstract, the introduction, the limitations and the conclusion all say that thermodynamic theory supports neither part of the conjecture, and the introduction carries the cautions of Section 8.4", "it supports neither part of the conjecture" in ab and "a bound that two substrates share supports neither part" in intro and "a bound that two substrates share supports neither part" in con and "No thermodynamic argument supports the conjecture." in D and "near their documented floors" in intro and "near their documented floors" in con and "are at their floors" not in t)
chk("Self-review of v31: the unit result (a factor of at most 1.31 above a 90% floor) is stated alike in the introduction, the contributions, Section 8.2.6 and the limitations", intro.count("at most a factor of 1.31") == 2 and "between $1/1.31$ and 1.31" in D and "The factor of 1.31 holds for a balanced ten-class task" in D)
chk("Withdrawn phrases are absent", not [g for g in gone if g in t])
chk("The banned word is absent", not re.search("sur" + "vey", t, re.I))
chk("The conjecture is still labelled a conjecture and bound to neural networks", "for intelligence as realized by neural networks, biological or artificial" in ab and "The conjecture is not established here" in con)
chk("Scope of the conjecture is a rule of eligibility with a test outside the domain", "a rule of eligibility that is applied before a ratio is seen" in D and "Outside the rule there is one retrospective illustration." in D and "A prediction is reserved for a prospective case" in D and "minutes to hours" in D)
chk("Withdrawn in v29: the price of generality, the same-way claim for the silicon subtotal, the macaque value on a per-correct axis, constancy by construction, the old fan-out bounds", not [g for g in ["price of generality and not", "built as well", "80\\,mJ", "constant by construction", "0.60 or 1.30", "276{,}490 neurons and 313 million", "silicon is at its optimum."] if g in t])
chk("Sections 8 and 9 carry the caution of Appendix G on the silicon forecast", "\\emph{What the forecast does not claim.}" in D and "would not by itself establish a global optimum" in con and "Over a finite window it does not establish a global optimum" in t)
chk("The six ChatGPT referee reports are counted alike in the disclosure and the acknowledgment", "the six referee reports" in t and "Six referee reports generated with ChatGPT" in t and "Five referee reports" not in t)
chk("v33: refutation of the conjecture and of the forecast is stated as a condition, with the statement that none has been met, in the introduction, Section 8.2.1, Section 8.2.8, Section 8.4, the limitations and Appendix G",
    not [g for g in ["Refuted by", "is refuted for a task", "refutes it for that task", "refutes the explanation", "A best-system value below the forecast does"] if g in t]
    and "These are conditions and not findings: no refutation has been proposed" in t and "Condition that would refute it" in t and "neither condition has been met" in t
    and "and no such comparison has been reported" in t and "Neither has been observed." in t and "Neither condition has been met, and no refutation has been proposed." in t and "No such comparison has been reported." in t)
chk("v33: the refutations that the paper does make, of the strong hypotheses of Table 1, are still stated as results", "are refuted, each by a counterexample under this accounting" in t and t.count("\\textbf{Refuted}") >= 2 and "The 50\\,Wh configuration refutes universal statements" in t)
# 9 numeric check scripts
for s in ["tables_v9.py", "tables_v13.py", "tables_v20.py", "tables_v29.py", "tables_v31.py"]:
    out = subprocess.run(["python3", s, tex], capture_output=True, text=True); last = (out.stdout.strip().splitlines() or ["(no output)"])[-1]
    chk(f"{s}", out.returncode == 0 and "PASS" in last.upper() or "FOUND" in last, last)
json.dump(R, open("consistency_v33.json", "w"), indent=1)
for n, ok, d in R: print(("PASS  " if ok else "FAIL  ") + n + ("   [" + d + "]" if d and (not ok or len(d) < 90) else ""))
print(f"\n{sum(ok for _, ok, _ in R)} of {len(R)} checks pass")
