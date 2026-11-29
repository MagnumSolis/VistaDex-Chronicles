# Paper: Evidence Before Judgement (CHI 2027 short paper draft)

`main.tex` (ACM `acmart`, `sigconf`), `refs.bib`, `figures/`. Build with TeX Live (or upload the folder to Overleaf):

```bash
cd paper && latexmk -pdf main.tex
```

Figures come from the analysis tables, which stay outside the repo:

```bash
node analysis/study_analysis.mjs ~/vistadex-study/data/events.json --out ~/vistadex-study/analysis
python3 paper/scripts/deep_analysis.py ~/vistadex-study    # data/events.json, data/comparisons.json, analysis/
python3 paper/scripts/make_figures.py ~/vistadex-study/analysis
```

`figures/fig-report.png` is a screenshot of the hand-checked MinuteMate sample report (pitch edition, Sample reports → 15).

## Which track (rules read from chi2027.acm.org on 29 Nov 2026)

| | Student Research Competition | Posters |
|---|---|---|
| Submission | 5 pages single column, references excluded | 4 pages single column, references excluded, **plus an A0 poster** and "key discussion points" |
| Anonymous | no | yes |
| Authors | undergraduate teams allowed; graduate students single-author; **advisor may not be an author**; presenter needs ACM student membership | anyone; **4 authors must review** for the track |
| Presenting | **in person only** (poster round, then a talk for the top 3); prizes $500/300/200 | in person **or remotely by pre-recorded video** |
| Archival | published in the ACM DL as an extended abstract | published as an extended abstract but declared non-archival, so the work can grow into a full paper |
| Deadline | 21 Jan 2027 AoE (notification 18 Feb) | 21 Jan 2027 AoE (notification 18 Feb) |

You may submit to only one track. Recommendation: **Posters**, unless one undergraduate is sure they can travel to CHI and wants to compete.
The draft is in single-column format, anonymous, with the body ending on page 4 (Posters limit). For SRC, remove `anonymous`
from the class options, add the authors, and use the fifth page for stakeholder findings and the open-answer coding.

## Numbers

Every number in the paper comes from the Research Console export of 29 Nov 2026 (50 sessions, 18 complete pairs):
the console's own analysis (`analysis/study_analysis.mjs`), `scripts/deep_analysis.py` (every event type: evidence
inspection per run, prior AI trust, carry-over between parts, time on task, within-run vote discrimination), plus Holm corrections, rank-biserial effect sizes,
robustness subsets (slider moved, fixed ideas, study-19+), Fisher/χ² tests on claim votes, and sign tests on
preferences. Rerun on a fresh export before submitting, since data collection is still open.

## Before submission (TODO(team), also in red in the PDF)

1. **Stakeholders:** add what the stakeholder conversations actually found (e.g. the PIEDS interview), with dates and n. The course rubric asks for the need/requirement list; R1–R5 are currently derived from the product principles and the literature.
2. **Ethics:** state the approval or exemption the study ran under.
3. **Open answers:** two team members code them independently and report agreement (STUDY-PROTOCOL §7, item 8). The quoted phrases are short and anonymous; make sure the notice covered quoting.
4. **References:** read every cited paper and check each claim made about it (docs/GUIDE.md: cite only what you have read). The bibliographic details were written from memory and need checking against the DOI or arXiv page.
5. **AI disclosure:** ACM's authorship policy requires disclosing generative-AI use (acknowledgements). The blog post is a separate deliverable that must be 100% your own writing.
6. **Authors and advisor** as the chosen track requires.
7. **Optional, stronger:** fill the answer key (`DEFAULT_ANSWER_KEY` in worker/src/research-join.js) to report appropriate reliance per claim, and recruit beyond 20 pairs.

## Course rubric (final report, Dec 15): where each criterion is covered

| Rubric item | Section |
|---|---|
| Stakeholder problem, need/requirement list, need met | Introduction (stakeholders, R1–R5), Discussion; TODO 1 |
| Strategy and why it is reasonable (literature) | Related Work, System |
| Design decisions, pros and cons | System → Interface decisions and trade-offs |
| Validation of the UX, test method, validity problems | Study, Results (robustness), Limitations |
| Feasibility, extensibility, daily use, alternatives, society | Discussion → Feasibility and extensibility; graveyard ethics |
