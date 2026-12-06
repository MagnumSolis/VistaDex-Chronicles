# What the study data shows: every telemetry stream, analysed

Source: the Research Console export of 6 Dec 2026 (snapshot 13:04 UTC; 4,387 events, 61 sessions, 4 TEST sessions
left out; 35 rows in the comparisons table; 68 pipeline traces). The study ran from 23 November to 1 December 2026
(study-17 to study-24). Numbers come from `analysis/study_analysis.mjs`, `paper/scripts/deep_analysis.py` and
`paper/scripts/stats.py`; the paper's copies are in `paper/generated/numbers.tex` (regenerate with
`paper/scripts/run_all.sh <data dir>`). Aggregates only; participant data stays outside the repo.
**Exploratory** marks tests that were not in the pre-specified plan (docs/STUDY-PROTOCOL.md §7). Small n
throughout: read effect sizes, CIs and counts, not just p. CIs are bootstrap 95% (10,000 resamples, seed 1).

Since the 29 Nov export: two more complete pairs (20 of 30 enrolled, was 18 of 28). The direction of every result is
unchanged; the primary test and the label tests got stronger, the "moved slider" sensitivity is still not significant,
and "more accurate" now survives Holm.

## 1. The headline, and why "confidence change ≈ 0" is not a failure

| | AI chatbot | VistaDex |
|---|---|---|
| Confidence before → after (20 complete pairs of 30 enrolled) | 56 → 41 | 56 → 56 |
| Went down / unchanged / up | 15 / 2 / 3 | 8 / 4 / 8 |
| Change against zero (exact Wilcoxon) | p = .001 | p = .75 |

**H1 (primary):** VistaDex minus chatbot change, median +18 points, W+ = 115, W− = 21 (16 non-zero pairs), exact
p = .012, rank-biserial r = 0.69 [0.20, 1.00].

VistaDex is not meant to push confidence either way, so "better" can't mean "moved confidence more". The useful
question is **whether judgement followed evidence or authority**:

1. **The chatbot's effect scaled with prior trust in AI** (exploratory): Spearman ρ = −0.76 [−0.86, −0.57],
   p < .001. High-trust participants (≥ 5 of 7, n = 10) changed by −29 points, the rest by −2. For VistaDex the
   relation was weaker, ρ = −0.45 [−0.78, 0.01], p = .048 (−5 vs +4). Prior AI *use* points the same way for the
   chatbot (ρ = −0.44, p = .055). The signature of automation bias.
2. **VistaDex's average of zero is two groups** (exploratory, H4 as an association): the 9 participants who opened
   its evidence (expanded sources or opened a source page) changed by −8 and trusted it a little less (5.1 vs 5.5);
   the 11 who didn't changed by +6. Mann-Whitney p = .085, Cliff's δ = −0.46 [−0.85, 0.01]. The same split shows
   no difference for the chatbot (−13 vs −18, p = .65), so it is not just "careful people".
3. **The labels were read** (H3): within a run, people agreed more with confirmed than with unverified claims in 11 of
   16 runs (1 the other way, 4 ties; exact sign test p = .006). Permutation test on the whole status × vote table
   (χ² = 16.7): p = .011. 46% of votes on contradicted claims were disagreements, against 9% on confirmed.
4. **Honesty** (H5): 18 of 20 chose VistaDex as more honest about uncertainty (Holm-adjusted p = .002).
5. **The counter-finding, which must be reported** (exploratory): chatbot drops were larger for ideas whose
   VistaDex report had more contradicted claims (ρ = −0.55 [−0.83, −0.15], p = .018, n = 18), so the chatbot's
   scepticism was partly warranted. Changes after VistaDex did *not* track that count (ρ = +0.28 [−0.23, 0.72]):
   claim-level evidence may not add up to an overall judgement. That argues for a synthesis line.

Without an answer key per idea, none of this is **calibration**. Filling `DEFAULT_ANSWER_KEY`
(worker/src/research-join.js) for ideas A, B, D, E would let the console compute appropriate reliance per claim.

## 2. Sensitivity of H1 (pre-specified in plan v3; all reported)

| Analysis | n | Estimate | p | Effect [95% CI] |
|---|---|---|---|---|
| Primary: change, VistaDex − chatbot | 20 | median +18 | .012 | r = 0.69 [0.20, 1.00] |
| (a) Only pairs that moved the VistaDex "before" slider | 10 | median +5 | .31 | r = 0.50 [−0.33, 1.00] |
| (b) Confidence after instead of change | 20 | median +12 | .010 | r = 0.69 [0.28, 0.96] |
| (c) Mixed model `confidence ~ tool × time + order + (1 | participant)`, tool × time | 20 × 4 | b = 15.5 points (SE 6.5) | .017 | [2.8, 28.2] |
| Order check (Mann-Whitney on the difference) | 11 + 9 | | .44 | |
| First part only (between subjects) | 11 + 9 | −17 vs −6 | .24 | δ = 0.32 |

Reading: (b) and (c) agree with the primary test; (a) points the same way but is not significant, and 10 of 20
VistaDex "before" sliders stayed at the default of 50. Suggestive, not established.
Carry-over: the second part's "before" equalled the first part's "after" in only 8 of 20 pairs (mean gap +9).

## 3. Secondary measures (Holm across 7)

| Measure | Chatbot median [IQR] | VistaDex median [IQR] | p | Holm p | r [95% CI] |
|---|---|---|---|---|---|
| Confidence after (0–100) | 45 [27.5, 52.5] | 50 [48.8, 70] | .010 | .068 | 0.69 [0.28, 0.96] |
| Trust (1–7) | 5 [4, 5] | 5.5 [5, 6] | .018 | .11 | 0.77 [0.34, 1.00] |
| Useful (1–7) | 5 [4, 6] | 5 [4, 6] | .56 | .85 | 0.22 [−0.40, 0.77] |
| Helped see what to verify (1–7) | 5 [4, 5.2] | 5.5 [4.8, 6] | .13 | .54 | 0.55 [−0.09, 1.00] |
| Effort (1–7) | 5 [4, 6] | 4 [3, 5.2] | .37 | .85 | −0.32 [−0.85, 0.40] |
| Sources checked, self-report (0–2) | 1 [0, 1.2] | 0 [0, 1] | .28 | .85 | −0.44 [−1.00, 0.25] |
| Time on the part (min) | 4.3 [2.7, 7.3] | 7.2 [4.9, 9.1] | .019 | .11 | 0.59 [0.15, 0.91] |

No secondary measure survives Holm. Means: trust 4.7 vs 5.3, effort 4.8 vs 4.3.

## 4. Evidence use (H2): people did open the evidence (44% of runs)

The console's "evidence opened" counts only clicks out to a source page (3 runs). The events also log **"Show sources"
presses, which expand the quoted evidence inside the report** (39 presses), and score-breakdown opens.

| Of 36 completed VistaDex runs | Runs |
|---|---|
| Expanded sources in the report | 13 (36%) |
| Opened a source page | 3 |
| Opened "How this was calculated" | 7 |
| Any of these, or expanded a claim | 16 (44%) |

Self-report misses this: 19 of 22 said they checked 0 sources after VistaDex, and 24 of 24 after the chatbot.
Suggested console fix: count `sources_toggle` as evidence opened (TODO(team): the console change is small).

## 5. Labels and preferences

- Agreement by status (136 latest votes, 27 runs): confirmed 78%, disputed 58%, contradicted 54%, unverified 49%.
  Only 6 of 27 runs agreed with every claim. 19 of 26 (73%) read "unverified" as "not enough independent sources
  either way".
- Objections drew 50% agreement regardless of severity (high 46%, low 50%). 7 "This looks wrong" flags.
- Six forced choices (n = 20; VistaDex / chatbot / same; exact sign test; Holm across six):
  honest about uncertainty 18/2/0 (p < .001, Holm .002); more accurate 15/3/2 (.008, .038);
  showed the risks 12/6/2 (.24, .63); helped more overall 11/5/4 (.21, .63); better for deciding 11/4/5 (.12, .47);
  better evidence 9/4/7 (.27, .63). The option shown first was not favoured (51 of 100 non-"same" choices, p = .92).

## 6. The chatbot answers (exploratory)

- Median pasted answer 1,528 words, 14 links that survived the paste (VistaDex reports: median 22 sources),
  5.9 hedges per 1,000 words; 5 answers contained an explicit verdict phrase.
- None of length (ρ = −0.12), links (−0.06), verdict phrases (0.29) or hedge rate (0.36) predicts the chatbot's
  effect (all p ≥ .12). Prior trust in AI does (above).
- Chatbots in complete pairs: ChatGPT 6, Claude 6, Gemini 6, Copilot 1, other 1; 15 said it searched the web.

## 7. Who and how

- 35 study registrations (TEST codes excluded), 30 enrolled participants with a code, 20 complete pairs.
  Complete pairs: 12 students, 5 founders, 2 investors, 1 without a role; 11 chatbot first, 9 VistaDex first;
  13 fixed ideas and 7 own.
- Runs: 43 started, 36 completed (all live), median 73 s (IQR 47–91), 4 failed (3 timeouts at 240 s).
  Claims per run median 5; across 182 claims 42% confirmed, 38% unverified, 12% contradicted, 8% disputed.
- Graveyard: 1,045 entries, each confirmed by two sources (`/graveyard/stats`, 6 Dec).
- Graveyard quiz on the waiting screen: started in 14 of 43 live runs, 50% of answers correct.

## 8. Open answers: first-pass themes (one coder; TODO(team): two coders)

After the chatbot, "why" answers were mostly verdicts on the idea (4: "the idea is a flop", "a pretty tarpit idea",
"not worth investing", "the cons outweigh"); one new answer (30 Nov) listed reasons the idea could fail. After
VistaDex they named what to look into (3: competitors, legal problems, cons) and one found the report "very
confusing". Preference reasons: structure and visual clarity (3), labels show what to research (1), wants more
depth (1), familiarity with the chatbot (1). The two new pairs added no new preference reasons.

## 9. What to change before more data is collected

1. Force a deliberate "before" answer: start the slider unset, or require a touch (sensitivity (a) depends on it).
2. Count in-report source expansion as evidence opened, in the console and the paper.
3. Fill the answer key, so appropriate reliance can be measured.
4. Add a synthesis line that says what the contradicted claims mean for the idea, without a verdict.
5. Recruit beyond 20 pairs, balanced across ideas, with more investors and accelerator staff.
