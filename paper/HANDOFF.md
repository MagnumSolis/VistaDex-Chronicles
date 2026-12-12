# Handoff: the CHI 2027 paper (state on 6 Dec 2026)

For the next Claude session (Lakshit's) picking up the paper. Read this, then `paper/README.md`,
`paper/PLAN-v3.md` (phases B–D are done; E–I are the video, owned by another session) and `CLAUDE.md`.

## Where things are

| What | Where |
|---|---|
| Branch with this work | `claude/intelligent-hamilton-3dl2im` (= `claude/charming-meitner-r2hv2c` + the paper v3 commit) |
| Paper source (one file, two builds) | `paper/main.tex`; `paper/build.sh [submission\|preview\|both]` |
| PDFs | `paper/main-submission.pdf` (CHI Posters: manuscript, anonymous, body ends on page 4) and `paper/main-preview.pdf` (sigconf, two columns) |
| Every number in the text | `paper/generated/numbers.tex` (macros such as `\NPairs`, `\PrimaryP`), written by `paper/scripts/stats.py`; never type a number by hand |
| Tables | `paper/generated/table1.tex`, `robustness.tex`, `features.tex` (generated) |
| Figures | `paper/figures/fig-report.png` (Fig 1, live site), TikZ in main.tex (Fig 2), `fig-confidence-{595,700}.pdf` (Fig 3), `fig-votes-prefs-{595,700}.pdf` (Fig 4) |
| Long-form reading of the data | `paper/INSIGHTS.md` |
| Whole pipeline | `paper/scripts/run_all.sh <data dir outside the repo>` (analysis → numbers → figures at both widths → Fig 1 crop → both PDFs; ~1 min) |
| Video (do not edit here) | `paper/video/` belongs to the video session |

## How to refresh the data (participant data never goes into the repo)

1. Export into a folder **outside** the repo (`$D/data/`): `events.json`, `comparisons.json`, `traces.json` from
   `GET https://vistadex-proxy.vistadex-team.workers.dev/export?table=<t>&full=1&format=json` with the export
   token (in a Claude cloud session the proxy injects it: never put a token in a URL or a file), and
   `snapshot.txt` with the export time (`date -u +%FT%TZ`), and `graveyard_stats.json` from `GET /graveyard/stats` (graveyard size in the text).
2. Fig 1 screenshot: `node paper/scripts/capture_fig1.cjs $D/shots` (live site, "Use without recording", fails if
   any POST was sent).
3. `paper/scripts/run_all.sh $D`. Check: no `Overfull` in `paper/main-*.log`; the submission's CONCLUSION is still on
   page 4 (`pdftotext -f 4 -l 5 -layout paper/main-submission.pdf - | grep -E "CONCLUSION|REFERENCES"`).
4. Update `paper/INSIGHTS.md` by hand from `paper/generated/numbers.json` if any number moved.

Tooling: TeX Live with acmart and Libertine (`apt-get install latexmk texlive-latex-extra texlive-publishers
texlive-fonts-extra texlive-science fonts-linuxlibertine`); Python with numpy, pandas, scipy, statsmodels,
matplotlib, pillow, fonttools; Node with Playwright (preinstalled in Claude cloud sessions).

## Snapshot and headline results (export of 6 Dec 2026, 13:04 UTC)

4,387 events, 61 sessions (4 TEST excluded), 35 comparison rows, 68 traces; graveyard 1,045 confirmed entries.
**20 complete pairs of 30 enrolled**; study ran 23 Nov to 1 Dec 2026 (study-17 to 24). The paper always uses these
exact numbers (the videos say "around 30"; the paper never does).

- H1 (primary): VistaDex − chatbot confidence change, median +18, exact Wilcoxon p = .012, r = 0.69 [0.20, 1.00].
  Chatbot 56 → 41 (p = .001); VistaDex 56 → 56 (p = .75).
- Sensitivity: confidence after p = .010; mixed model tool × time b = 15.5 [2.8, 28.2], p = .017; **only pairs that
  moved the slider (n = 10): median +5, p = .31**. Still read H1 as suggestive.
- Exploratory: prior AI trust × chatbot change ρ = −0.76 [−0.86, −0.57] (VistaDex −0.45); opened evidence −8 vs not +6
  (p = .085, δ = −0.46); contradicted claims × chatbot change ρ = −0.55 (chatbot scepticism partly warranted).
- Labels: confirmed > unverified agreement within run, 11 of 16 runs, sign test p = .006; permutation p = .011.
- Preferences (Holm across six): honest about uncertainty 18 of 20 (p = .002); more accurate 15 vs 3 (p = .038).
  No secondary measure survives Holm (smallest: confidence after, .068).

The 29 Nov version (18 of 28 pairs, p = .033) is in git history (commit before the 6 Dec update).

## Decisions taken (don't undo without asking the user)

- Track: CHI 2027 **Posters** (4 pages excluding references, anonymous; due 21 Jan 2027 AoE). The appendix does
  not count, so in the submission build Table 1 lives in Appendix A; in the preview it is in Results.
- The submission (4 pages) has no R1–R5 list, design-rationale table or feasibility/ethics paragraphs. The
  **preview build is the course final report (due 15 Dec)** and has all of them inside `\ifsubmission\else … \fi`
  (stakeholders + R1–R5, "From the literature to the requirements", "Design trade-offs" + Table 1 design rationale,
  "Feasibility and extensibility", "Ethics and society", "Next"). Edit them there only.
- One colour encoding everywhere: chatbot #E69F00 (orange, circles), VistaDex #0B3B2C (deep green, squares),
  series labelled directly; status hues only as small tags beside the written status.
- Fig 1 uses the hand-checked MinuteMate **sample** report on the live site (caption says so), so it did not spend a
  live run from the daily cap. A real live-run screenshot is an option if the user wants it.
- No status-colour text in the body; effect sizes always beside p; "exploratory" on everything not pre-specified
  (docs/STUDY-PROTOCOL.md §7).

## Open items (red `\todo{}` in the PDF; listed in `paper/README.md` too)

1. Stakeholder findings (who, when, n): Introduction.
2. Ethics approval or exemption: Study → Participants.
3. Independent coders for the open answers (Aditya, Richeek, Kushagra, 12-13 Dec); Appendix D is one coder's first pass.
4. Acknowledgements and the ACM generative-AI disclosure: a draft is in the acks (team confirms the wording).
5. Authors: course report: Aditya Pradhan, Lakshit Tanwar, Richeek Mishra (set 6 Dec). The CHI Posters author list is open until submission (21 Jan 2027). Hidden in the anonymous build.
6. Check every reference against its DOI/arXiv page, and that each claim about it is right.
7. CHI Posters version (paper/PLAN-v5.md, Part 2): fill `DEFAULT_ANSWER_KEY` (worker/src/research-join.js) to measure appropriate reliance;
   recruit beyond 20 pairs; start the "before" slider unset.

## Rules that bite

- `CLAUDE.md`: ask the user before the first push; never commit secrets; participant data and recordings stay out
  of the repo (`paper/generated/` holds aggregates only).
- Don't touch `paper/video/` (other session), `prototype/core/`, `worker/` or the telemetry contract unless asked.
- After editing text, rebuild both and re-check the 4-page limit; the submission is exactly at the limit, so any
  added sentence needs a cut elsewhere.
