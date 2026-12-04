"""Self-review cross-checks (run on v31, rerun on v32): every number stated in the abstract, the introduction and the
conclusion is traced to the body; stale values and withdrawn statements are searched for; counts of things named in
words are compared with the things themselves."""
import re, sys, json
t = open(sys.argv[1]).read()
def seg(a, b): return t[t.index(a):t.index(b)]
ab = seg("\\begin{abstract}", "\\end{abstract}")
intro = seg("\\section{Introduction}", "\\section{Why existing comparisons")
con = seg("\\section{Conclusion}", "\\paragraph{Code and data.}")
body = t[t.index("\\section{Why existing comparisons"):t.index("\\section{Conclusion}")] + t[t.index("\\paragraph{Code and data.}"):]
num = re.compile(r"(?<![\w.\\{])(\d[\d{},]*\.?\d*)(?:\\,|~| )?(\\%|Wh|kWh|MWh|J|\$\\mu\$J|mJ|W|ms|s\b|bits|times|-fold|fold)?")
def numbers(s):
    out = set()
    s = re.sub(r"\\(?:ref|eqref|cite|label)\{[^}]*\}", "", s)
    for m in num.finditer(s):
        v = m.group(1).rstrip(".,").replace("{,}", ",")
        if re.fullmatch(r"\d", v) and not m.group(2): continue          # bare single digits: enumerations
        out.add((v, m.group(2) or ""))
    return out
R = {}
for name, s in (("abstract", ab), ("introduction", intro), ("conclusion", con)):
    miss = []
    for v, u in sorted(numbers(s)):
        raw = v.replace(",", "{,}")
        if raw not in body: miss.append(v + (" " + u if u else ""))
    R[name] = miss; print(f"{name}: {len(numbers(s))} numbers, not found verbatim in the body: {miss}")
print()
stale = ["one second (assumed)", "20\\,J", "21\\,J", "3.2\\,J", "four to six", "four to seven", "7 to 310", "0.60 or", "1.3 to 14", "price of generality and", "276{,}490", "313{,}201{,}664", "93.9\\%", "80\\,mJ", "two service schedules",
         "are at their floors", "at its optimum", "common floor", "as predicted", "Five referee", "six orders", "seven orders", "Landauer limit", "Landauer's limit", "near the limit", "intensional", "intrinsic", "extensional", "anecdot"]
for g in stale:
    n = t.count(g); where = sorted({t[:m.start()].count("\n") + 1 for m in re.finditer(re.escape(g), t)})
    print(f"{g!r:32s} {n:3d}  lines {where[:12]}")
print()
words = {"five hypotheses": "Five hypotheses", "seven comparisons": "seven comparisons", "29 ": "29 open-weight|29 configurations|29 machine", "five predictions": "five predictions", "three matched boundaries": "three matched boundaries", "six steps": "six steps"}
for k, pat in words.items(): print(k, len(re.findall(pat, t)))
print("items in tab:predictions:", len(re.findall(r"\\\\", seg("\\label{tab:predictions}", "\\end{table}"))) if "\\label{tab:predictions}" in t else "n/a")
print("abstract words:", len(re.sub(r"\\[a-zA-Z]+(\{[^}]*\})?", " ", ab).split()))
