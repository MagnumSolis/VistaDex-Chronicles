# What the study data shows: every telemetry stream, analysed

Source: the Research Console export of 29 Nov 2026 (snapshot 23:59 UTC; 3,645 events, 51 sessions, 1 TEST session
left out; 31 rows in the comparisons table; 63 pipeline traces). The study ran from 23 to 29 November 2026
(study-17 to study-24). Numbers come from `analysis/study_analysis.mjs`, `paper/scripts/deep_analysis.py` and
`paper/scripts/stats.py`; the paper's copies are in `paper/generated/numbers.tex` (regenerate with
`paper/scripts/run_all.sh <data dir>`). Aggregates only; participant data stays outside the repo.
**Exploratory** marks tests that were not in the pre-specified plan (docs/STUDY-PROTOCOL.md §7). Small n
throughout: read effect sizes, CIs and counts, not just p. CIs are bootstrap 95% (10,000 resamples, seed 1).

The export held one event more than the v2 analysis and no new sessions, so the results are unchanged; what is new
is the effect sizes with CIs, the three pre-specified sensitivity analyses, Holm across the six preferences, the
permutation test on votes, and three corrections (participant roles, study dates, TEST session in event counts).

## 1. The headline, and why "confidence change ≈ 0" is not a failure

| | AI chatbot | VistaDex |
|---|---|---|
| Confidence before → after (18 complete pairs of 28 enrolled) | 53 → 39 | 54 → 53 |
| Went down / unchanged / up | 13 / 2 / 3 | 7 / 4 / 7 |
| Change against zero (exact Wilcoxon) | p = .003 | p = .87 |

**H1 (primary):** VistaDex minus chatbot change, median +10 points, W+ = 86, W− = 19 (14 non-zero pairs), exact
p = .033, rank-biserial r = 0.64 [0.09, 1.00].

VistaDex is not meant to push confidence either way, so "better" can't mean "moved confidence more". The useful
question is **whether judgement followed evidence or authority**:

1. **The chatbot's effect scaled with prior trust in AI** (exploratory): Spearman ρ = −0.79 [−0.89, −0.59],
   p < .001. High-trust participants (≥ 5 of 7, n = 9) changed by −28 points, the rest by −2. For VistaDex the
   relation was weaker, ρ = −0.43 [−0.80, 0.08], p = .078 (−5 vs +4). Prior AI *use* points the same way for the
   chatbot (ρ = −0.46, p = .056). The signature of automation bias.
2. **VistaDex's average of zero is two groups** (exploratory, H4 as an association): the 9 participants who opened
   its evidence (expanded sources or opened a source page) changed by −8 and trusted it a little less (5.1 vs 5.6);
   the 9 who didn't changed by +7. Mann-Whitney p = .083, Cliff's δ = −0.49 [−0.90, 0.01]. The same split shows
   no difference for the chatbot (−13 vs −17, p = .76), so it is not just "careful people".
3. **The labels were read** (H3): within a run, people agreed more with confirmed than with unverified claims in 9 of
   13 runs (1 the other way, 3 ties; exact sign test p = .021). Permutation test on the whole status × vote table
   (χ² = 11.5): p = .071. 42% of votes on contradicted claims were disagreements, against 10% on confirmed.
4. **Honesty** (H5): 16 of 18 chose VistaDex as more honest about uncertainty (Holm-adjusted p = .008).
5. **The counter-finding, which must be reported** (exploratory): chatbot drops were larger for ideas whose
   VistaDex report had more contradicted claims (ρ = −0.69 [−0.87, −0.33], p = .003, n = 16), so the chatbot's
   scepticism was partly warranted. Changes after VistaDex did *not* track that count (ρ = +0.32 [−0.22, 0.74]):
   claim-level evidence may not add up to an overall judgement. That argues for a synthesis line.

Without an answer key per idea, none of this is **calibration**. Filling `DEFAULT_ANSWER_KEY`
(worker/src/research-join.js) for ideas A, B, D, E would let the console compute appropriate reliance per claim.

## 2. Sensitivity of H1 (pre-specified in plan v3; all reported)

| Analysis | n | Estimate | p | Effect [95% CI] |
|---|---|---|---|---|
| Primary: change, VistaDex − chatbot | 18 | median +10 | .033 | r = 0.64 [0.09, 1.00] |
| (a) Only pairs that moved the VistaDex "before" slider | 8 | median +2 | .69 | r = 0.33 [−0.60, 1.00] |
| (b) Confidence after instead of change | 18 | median +10 | .025 | r = 0.65 [0.16, 0.96] |
| (c) Mixed model `confidence ~ tool × time + order + (1 | participant)`, tool × time | 18 × 4 | b = 14.2 points (SE 7.1) | .045 | [0.3, 28.0] |
| Order check (Mann-Whitney on the difference) | 9 + 9 | | .66 | |
| First part only (between subjects) | 9 + 9 | −16 vs −6 | .37 | δ = 0.26 |

Reading: (b) and (c) agree with the primary test; (a) does not, and 10 of 18 VistaDex "before" sliders stayed at
the default of 50. The result leans on the default-slider pairs, so it is suggestive, not established.
Carry-over: the second part's "before" equalled the first part's "after" in only 8 of 18 pairs (mean gap +8).

## 3. Secondary measures (Holm across 7)

| Measure | Chatbot median [IQR] | VistaDex median [IQR] | p | Holm p | r [95% CI] |
|---|---|---|---|---|---|
| Confidence after (0–100) | 35 [22.5, 50] | 50 [46.2, 67.5] | .025 | .15 | 0.65 [0.16, 0.96] |
| Trust (1–7) | 5 [4, 5] | 6 [5, 6] | .036 | .18 | 0.73 [0.25, 1.00] |
| Useful (1–7) | 5 [4, 6] | 5 [4, 6] | .56 | 1 | 0.22 [−0.42, 0.77] |
| Helped see what to verify (1–7) | 5 [4, 5] | 5.5 [4.2, 6] | .13 | .54 | 0.55 [−0.07, 1.00] |
| Effort (1–7) | 4.5 [4, 5.8] | 4 [3.2, 5.8] | .65 | 1 | −0.18 [−0.78, 0.58] |
| Sources checked, self-report (0–2) | 1 [0, 1] | 0 [0, 0.8] | .27 | .82 | −0.50 [−1.00, 0.27] |
| Time on the part (min) | 4.3 [2.6, 6.9] | 7.2 [4.5, 9.3] | .008 | .054 | 0.70 [0.29, 0.99] |

No secondary measure survives Holm. Means: trust 4.7 vs 5.3, effort 4.6 vs 4.4.

## 4. Evidence use (H2): people did open the evidence (38% of runs, not 9%)

The console's "evidence opened" counts only clicks out to a source page (3 runs). The events also log **"Show sources"
presses, which expand the quoted evidence inside the report** (35 presses), and score-breakdown opens.

| Of 32 completed VistaDex runs | Runs |
|---|---|
| Expanded sources in the report | 12 (38%) |
| Opened a source page | 3 |
| Opened "How this was calculated" | 7 |
| Any of these, or expanded a claim | 15 (47%) |

Self-report misses this: 17 of 20 said they checked 0 sources after VistaDex, and 21 of 21 after the chatbot.
Suggested console fix: count `sources_toggle` as evidence opened (TODO(team): the console change is small).

## 5. Labels and preferences

- Agreement by status (114 latest votes, 24 runs): confirmed 74%, disputed 64%, contradicted 58%, unverified 49%.
  Only 5 of 24 runs agreed with every claim. 17 of 23 (74%) read "unverified" as "not enough independent sources
  either way".
- Objections drew 50% agreement regardless of severity (high 46%, low 54%). 6 "This looks wrong" flags.
- Six forced choices (n = 18; VistaDex / chatbot / same; exact sign test; Holm across six):
  honest about uncertainty 16/2/0 (p = .001, Holm .008); more accurate 13/3/2 (.021, .11);
  helped more overall 11/3/4 (.057, .23); better for deciding 11/4/3 (.12, .36);
  showed the risks 11/5/2 (.21, .36); better evidence 9/3/6 (.15, .36).
  The option shown first was not favoured (47 of 91 non-"same" choices, p = .83).

## 6. The chatbot answers (exploratory)

- Median pasted answer 1,502 words, 14 links that survived the paste (VistaDex reports: median 21 sources),
  6.0 hedges per 1,000 words; 4 of 18 answers contained an explicit verdict phrase.
- None of length (ρ = −0.12), links (0.09), verdict phrases (0.26) or hedge rate (0.34) predicts the chatbot's
  effect (all p ≥ .17). Prior trust in AI does (above).
- Chatbots in complete pairs: ChatGPT 6, Claude 5, Gemini 5, Copilot 1, other 1; 13 said it searched the web.

## 7. Who and how

- 31 study registrations (TEST code excluded), 28 enrolled participants with a code, 18 complete pairs.
  Complete pairs: 10 students, 5 founders, 2 investors, 1 without a role (corrects v2's "8 students, 8 founders",
  which came from a different field); 9 in each order; 12 fixed ideas (A 6, E 4, C 1, D 1) and 6 own.
- Runs: 39 started, 32 completed (all live), median 59 s (IQR 46–91), 4 failed (3 timeouts at 240 s, 1 network
  error), 1 cancelled. Claims per run median 5; across 156 claims 38% confirmed, 42% unverified, 11% contradicted,
  9% disputed.
- Field track: 14 registrations (9 direct, 5 LinkedIn), 6 sessions with a run: descriptive only.
- Graveyard quiz on the waiting screen: started in 13 of 39 live runs, 38% of answers correct.

## 8. Open answers: first-pass themes (one coder; TODO(team): two coders)

After the chatbot, "why" answers were mostly verdicts on the idea (4: "the idea is a flop", "a pretty tarpit idea",
"not worth investing", "the cons outweigh"). After VistaDex they named what to look into (3: competitors, legal
problems, cons) and one found the report "very confusing". Preference reasons: structure and visual clarity (3),
labels show what to research (1), wants more depth (1), familiarity with the chatbot (1).

## 9. What to change before more data is collected

1. Force a deliberate "before" answer: start the slider unset, or require a touch (sensitivity (a) depends on it).
2. Count in-report source expansion as evidence opened, in the console and the paper.
3. Fill the answer key, so appropriate reliance can be measured.
4. Add a synthesis line that says what the contradicted claims mean for the idea, without a verdict.
5. Recruit beyond 20 pairs, balanced across ideas, with more investors and accelerator staff.
