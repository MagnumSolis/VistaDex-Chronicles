# Handoff: the CHI 2027 paper (state on 30 Nov 2026)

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
   `snapshot.txt` with the export time (`date -u +%FT%TZ`).
2. Fig 1 screenshot: `node paper/scripts/capture_fig1.cjs $D/shots` (live site, "Use without recording", fails if
   any POST was sent).
3. `paper/scripts/run_all.sh $D`. Check: no `Overfull` in `paper/main-*.log`; the submission's CONCLUSION is still on
   page 4 (`pdftotext -f 4 -l 5 -layout paper/main-submission.pdf - | grep -E "CONCLUSION|REFERENCES"`).
4. Update `paper/INSIGHTS.md` by hand from `paper/generated/numbers.json` if any number moved.

Tooling: TeX Live with acmart and Libertine (`apt-get install latexmk texlive-latex-extra texlive-publishers
texlive-fonts-extra texlive-science fonts-linuxlibertine`); Python with numpy, pandas, scipy, statsmodels,
matplotlib, pillow, fonttools; Node with Playwright (preinstalled in Claude cloud sessions).

## Snapshot and headline results (export of 29 Nov 2026, 23:59 UTC)

3,645 events, 51 sessions (1 TEST excluded), 31 comparison rows, 63 traces. **18 complete pairs of 28 enrolled**;
study ran 23–29 Nov 2026 (study-17 to 24). The paper always uses these exact numbers (the videos say "around 30";
the paper never does).

- H1 (primary): VistaDex − chatbot confidence change, median +10, exact Wilcoxon p = .033, r = 0.64 [0.09, 1.00].
  Chatbot 53 → 39 (p = .003); VistaDex 54 → 53 (p = .87).
- Sensitivity: confidence after p = .025; mixed model tool × time b = 14.2 [0.3, 28.0], p = .045; **only pairs that
  moved the slider (n = 8): p = .69**. Treat H1 as suggestive.
- Exploratory: prior AI trust × chatbot change ρ = −0.79 [−0.89, −0.59]; opened evidence −8 vs not +7
  (p = .083, δ = −0.49); contradicted claims × chatbot change ρ = −0.69 (chatbot scepticism partly warranted).
- Labels: confirmed > unverified agreement within run, 9 of 13 runs, sign test p = .021.
- Preferences: honest about uncertainty 16 of 18 (Holm p = .008); no secondary measure survives Holm.

Corrections made in v3 (already in the PDFs): roles are 10 students, 5 founders, 2 investors, 1 none (not 8/8/2);
the study started 23 Nov (19 Nov was the first field event); TEST is excluded from event-level counts.

## Decisions taken (don't undo without asking the user)

- Track: CHI 2027 **Posters** (4 pages excluding references, anonymous; due 21 Jan 2027 AoE). The appendix does
  not count, so in the submission build Table 1 lives in Appendix A; in the preview it is in Results.
- To fit 4 pages, the R1–R5 requirement list and the feasibility/ethics paragraph were cut. The **course final
  report (due 15 Dec)** needs both (rubric table in `paper/README.md`): restore them from the v2 draft
  (`git show a3e6fc4:paper/main.tex`) into the preview build only, e.g. inside `\ifsubmission\else … \fi`.
- One colour encoding everywhere: chatbot #E69F00 (orange, circles), VistaDex #0B3B2C (deep green, squares),
  series labelled directly; status hues only as small tags beside the written status.
- Fig 1 uses the hand-checked MinuteMate **sample** report on the live site (caption says so), so it did not spend a
  live run from the daily cap. A real live-run screenshot is an option if the user wants it.
- No status-colour text in the body; effect sizes always beside p; "exploratory" on everything not pre-specified
  (docs/STUDY-PROTOCOL.md §7).

## Open items (red `\todo{}` in the PDF; listed in `paper/README.md` too)

1. Stakeholder findings (who, when, n): Introduction.
2. Ethics approval or exemption: Study → Participants.
3. Two team coders for the open answers; Appendix D is one coder's first pass.
4. Acknowledgements and the ACM generative-AI disclosure (team decides the wording).
5. Authors: Aditya Pradhan, Lakshit Tanwar, Richeek Mishra (set 6 Dec; Kushagra Agnihotri is not an author by the team's decision). Hidden in the anonymous build.
6. Check every reference against its DOI/arXiv page, and that each claim about it is right.
7. Optional, stronger: fill `DEFAULT_ANSWER_KEY` (worker/src/research-join.js) to measure appropriate reliance;
   recruit beyond 20 pairs; start the "before" slider unset.

## Rules that bite

- `CLAUDE.md`: ask the user before the first push; never commit secrets; participant data and recordings stay out
  of the repo (`paper/generated/` holds aggregates only).
- Don't touch `paper/video/` (other session), `prototype/core/`, `worker/` or the telemetry contract unless asked.
- After editing text, rebuild both and re-check the 4-page limit; the submission is exactly at the limit, so any
  added sentence needs a cut elsewhere.
