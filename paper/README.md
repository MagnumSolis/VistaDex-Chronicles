# Paper: Evidence Before Judgement (CHI 2027 Posters extended abstract)

One source (`main.tex`, ACM `acmart`), two builds:

| Build | Command | Output | Format |
|---|---|---|---|
| submission | `./build.sh submission` | `main-submission.pdf` | `manuscript,review,anonymous`: what CHI requires; body ≤ 4 pages before references; figures at 5.95 in |
| preview | `./build.sh preview` | `main-preview.pdf` | `sigconf`, two columns, team placeholders: the publication look, for reading and the course final report; figures at 7.0 in (`figure*`) |

`./build.sh` (no argument) builds both. The switch is `\ifsubmission`, set by latexmk's `-usepretex`. In the
submission build Table 1 sits in the appendix (the appendix does not count toward the 4 pages); in the preview it
is in Results. Needs TeX Live with `acmart` and Linux Libertine (`texlive-publishers`, `texlive-fonts-extra`), or
upload the folder to Overleaf with `\def\buildmode{submission}` added as the first line of `main.tex`.

## Numbers and figures: one command

No number is typed by hand. `scripts/stats.py` writes `generated/numbers.tex` (one `\newcommand` per number, e.g.
`\NPairs`, `\PrimaryP`, `\TrustRhoChat`), `generated/table1.tex`, `robustness.tex`, `features.tex` and
`numbers.json`, all aggregates. From a fresh Research Console export:

```bash
D=~/vistadex-study                       # outside the repo
mkdir -p $D/data && cd $D/data && date -u +%FT%TZ > snapshot.txt
for t in events comparisons traces; do
  curl -s -H "Authorization: Bearer $EXPORT_TOKEN" -o $t.json \
    "https://vistadex-proxy.vistadex-team.workers.dev/export?table=$t&full=1&format=json"
done
cd - && paper/scripts/run_all.sh $D      # analysis -> numbers -> figures (both widths) -> both PDFs
```

`run_all.sh` runs `analysis/study_analysis.mjs` (the console's own joins), `scripts/deep_analysis.py`,
`scripts/stats.py`, `scripts/make_figures.py --width 5.95` and `--width 7.0`, `scripts/make_fig1.py`, then
`build.sh`. Python needs numpy, pandas, scipy, statsmodels, matplotlib, pillow and fonttools.

- **Figures 3 and 4** (`figures/fig-confidence-<w>`, `fig-votes-prefs-<w>`, `<w>` = 595 or 700) are drawn at their
  printed width in Linux Libertine (converted to TrueType by `scripts/libertine_ttf.py` so the PDF embeds it
  cleanly), 7.5–8.5 pt. Chatbot = #E69F00 (orange, circles), VistaDex = #0B3B2C (deep green, squares), labelled
  directly; status hues only as small tags beside the written status.
- **Figure 1** (`figures/fig-report.png`) is the live site: `node scripts/capture_fig1.cjs $D/shots` opens
  https://vistadex-app.pages.dev/, chooses "Use without recording" at the Welcome notice, opens the hand-checked
  MinuteMate sample report and expands one claim's sources at deviceScaleFactor 2; it fails if any POST (e.g.
  /events) was sent. `scripts/make_fig1.py $D/shots` crops it and adds the four callouts.
- **Figure 2** (study design) is TikZ in `main.tex`.

Inclusion: complete pairs, TEST codes excluded, study version kept as a column. Pre-specified analyses follow
docs/STUDY-PROTOCOL.md §7; everything else is labelled exploratory in the text. `INSIGHTS.md` is the long-form
reading of the same numbers.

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
The submission build is single-column and anonymous, with the body ending on page 4 (Posters limit). For SRC, drop `anonymous`
from the submission class options, add the authors, and use the fifth page for stakeholder findings and the open-answer coding.

## Snapshot

The current PDFs use the Research Console export of 6 Dec 2026 (4,387 events, 61 sessions, 4 TEST excluded,
35 comparison rows, 68 traces; **20 complete pairs of 30 enrolled**; study 23 Nov to 1 Dec 2026). Rerun `run_all.sh` on a fresh export before submitting, since data collection is still open.

## Before submission (TODO(team), also in red in the PDF)

1. **Stakeholders:** add what the stakeholder conversations actually found (e.g. the PIEDS interview), with dates and n. The course rubric asks for the need/requirement list; R1–R5 are currently derived from the product principles and the literature.
2. **Ethics:** the study was not reviewed by an ethics committee; the report says so, with how consent was taken (data-collection screen before any recording), that all participants were adults, took part voluntarily and were not paid, and how data is kept (12 months, random identifier, authors only).
3. **Open answers:** Aditya, Richeek and Kushagra code them independently in their own sheets (12-13 Dec), and the report gives the agreement (STUDY-PROTOCOL §7, item 8). The quoted phrases are short and anonymous; make sure the notice covered quoting.
4. **References:** read every cited paper and check each claim made about it (docs/GUIDE.md: cite only what you have read). The bibliographic details were written from memory and need checking against the DOI or arXiv page.
5. **AI disclosure:** ACM's authorship policy requires disclosing generative-AI use. A draft is in the acknowledgements (Claude for code, analysis scripts and text drafts; Gemini TTS voice in the videos); the team confirms or rewrites it. The blog post is a separate deliverable that must be 100% your own writing.
6. **Authors:** course report: Aditya Pradhan, Lakshit Tanwar, Richeek Mishra (team decision, 6 Dec). The CHI Posters author list is open; CHI fixes it at submission (21 Jan 2027), and every author can hold one of the four review slots. Add the advisor only if the track allows it.
7. **CHI Posters version:** fill the answer key (`DEFAULT_ANSWER_KEY` in worker/src/research-join.js) to report appropriate reliance per claim (plan: `paper/PLAN-v5.md`, Part 2).

## Course rubric (final report, Dec 15): where each criterion is covered

| Rubric item | Section |
|---|---|
| Stakeholder problem, need/requirement list, need met | Introduction (stakeholders and R1–R5, preview build only), Discussion; TODO 1 |
| Strategy and why it is reasonable (literature) | Related Work, incl. "From the literature to the requirements" (preview only), System |
| Design decisions, pros and cons | System: three rules, "Design trade-offs" and Table 1 design rationale (decision · why · cost · alternative; preview only) |
| Validation of the UX, test method, validity problems | Study, Results (caveats), Limitations, Appendix A–B |
| Feasibility, extensibility, daily use, alternatives, society | Discussion: "Feasibility and extensibility", "Ethics and society", "Next" (preview only); alternatives in Table 1 |
