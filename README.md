# Energy per Unit of Intelligence

**A Symmetric, Task-Level Comparison of Language Models and the Human Brain**

Satoshi Matsuoka, RIKEN Center for Computational Science (R-CCS), Kobe, Japan

Revised draft v33, 4 December 2026 · [Read the paper (PDF, 89 pages)](energy_per_intelligence_v33.pdf)

## Abstract

Does intelligence have an energy cost of its own, independent of whether a brain or a machine supplies it? Published AI-to-human energy ratios span six orders of magnitude, because each uses its own boundary, unit of output and treatment of failure. We place such instances on one common table: energy per correct result, with failures charged to both sides, at three matched boundaries.

First, humans and language models are broadly comparable. On the 2025 and 2026 AIME, 29 open-weight configurations scoring at least 80% spend 1.5 to 50 Wh of measured GPU energy per correct answer, against 4 to 5 Wh for a student's brain at the same score (20 W for three hours, assumed). Five comparisons in which both solvers are scored lie between 0.16 and 5.3 at the brain-against-accelerator boundary. Both popular answers, that the brain is far ahead and that AI already is, are refuted by counterexample. One anecdotal intrinsic comparison prices a published spiking CIFAR-10 classifier with the energy budgets of cortical components: about 10 or 28 microjoules per correct classification, an estimate for an artificial circuit and not the energy a person uses.

Second, we conjecture that, for intelligence as realized by neural networks, biological or artificial, the energy cost of verified cognitive work belongs to the work and not to the substrate, and that the same problems are expensive for both. Neuroscience and AI each have reasons to reject this, and no thermodynamic bound supports it.

Third, the variation that remains is either an artifact of measurement or a mark of where the two implementations differ in kind. If the conjecture holds, silicon, like the brain, may be approaching an energy optimum, and the most efficient intelligent system may combine people and machines. Training is a separate, conditional account.

**Status of the conjecture.** It is a conjecture and is not established. The paper states the conditions under which it would be refuted. No refutation has been proposed, and none of the evidence in the paper meets a condition.

## Poster

![One-slide poster of the paper](poster/Energy_per_Unit_of_Intelligence_poster.png)

The same poster as an editable file: [poster/Energy_per_Unit_of_Intelligence_poster.pptx](poster/Energy_per_Unit_of_Intelligence_poster.pptx). The poster says "intensional" where the paper says "intrinsic".

## What is here

| Files | What they are |
|---|---|
| `energy_per_intelligence_v33.pdf`, `.tex`, `figs/` | The paper, its LaTeX source and its figures |
| `arxiv_abstract_v32.txt` | The short abstract shown above (unchanged in v33) |
| `intrinsic_estimate.py`, `numbers_v29.json` | The component-price estimate of Section 7 and Appendix H |
| `cifar10h_window.py`, `cifar10h_information.py` and their `.json` outputs | Human decision time and label information on CIFAR-10 |
| `label_information.py`, `numbers_v31.json` | The check on the unit of Section 8.2.6 |
| `fit_process.py`, `numbers_v20.json` | The fits behind Sections 8.4 and 8.5 |
| `arc_human_aggregation.py` | Aggregation of the public ARC-AGI-2 human records |
| `make_fig*.py`, other `numbers_*.json` | Scripts that draw the figures, and the numbers they write |
| `tables_v*.py`, `consistency_v33.py`, `selfreview.py` | Checks of the numbers and claims in the paper against the scripts |
| `sources/RETRIEVALS.txt` | Dated record of what was retrieved from sources that change |
| `LICENSE` | CC0 1.0 Universal public-domain dedication |
| `MANIFEST.sha256` | SHA-256 of every file in this repository |

## Rebuild and check

Needs TeX Live with `pdflatex`, and Python 3 with `numpy` and `matplotlib` (`pandas` for the ARC script only).

```sh
for i in 1 2 3; do pdflatex -interaction=nonstopmode energy_per_intelligence_v33.tex > build_v33.log; done
python3 consistency_v33.py energy_per_intelligence_v33.tex    # expected last line: 44 of 44 checks pass
sha256sum -c MANIFEST.sha256
```

Run the check after the build: it reads the log and the `.aux` file that the build writes.

## Not in this repository

- **Raw third-party data.** The CIFAR-10H trial file and the ARC-AGI-2 human records are not redistributed. The two CIFAR-10H scripts take the path of the raw file as their argument; their outputs are included, so the paper rebuilds without it. Addresses are in the paper's reference list.
- **Referee reports and the responses to them.** The paper mentions them, and `sources/RETRIEVALS.txt` names them; they are not included here.
- **Earlier drafts.**

## License

[![CC0 1.0](https://licensebuttons.net/p/zero/1.0/88x31.png)](https://creativecommons.org/publicdomain/zero/1.0/)

To the extent possible under law, Satoshi Matsuoka has waived all copyright and related or neighboring rights to this work: the paper, its figures, the poster, the scripts and the data files in this repository. It is dedicated to the public domain under [CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/); the full text is in [`LICENSE`](LICENSE). You may copy, modify, distribute and use it, including commercially, without asking permission. Citation is appreciated and is not a condition.

The dedication covers the author's own work. It does not extend to third-party material that the paper cites or that the scripts read, such as the CIFAR-10H trial file and the ARC-AGI-2 human records, which stay under their own terms and are not included here.

## Use of AI tools

The paper was prepared with substantial assistance from Claude (Anthropic) and ChatGPT (OpenAI). The paper's statement on the use of AI tools says what each did. The author set the question, the framing and the scope, decided what to accept from each review, and is solely responsible for the content. The AI systems are not authors.
