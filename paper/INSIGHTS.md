# What the study data shows: every telemetry stream, analysed

Source: the Research Console export of 29 Nov 2026 (3,644 events, 51 sessions, 1 TEST session left out), the
comparisons table (31 rows with the pasted chatbot answer and the full VistaDex report), the console's own analysis
(`analysis/study_analysis.mjs`) and `paper/scripts/deep_analysis.py`. Aggregates only; participant data stays outside
the repo. **Exploratory** marks tests that were not in the pre-specified plan. Small n throughout: read effect
sizes and counts, not just p.

## 1. The headline, and why "confidence change ≈ 0" is not a failure

| | AI chatbot | VistaDex |
|---|---|---|
| Confidence before → after (18 pairs) | 53 → 39 | 54 → 53 |
| Went down / unchanged / up | 13 / 2 / 3 | 7 / 4 / 7 |
| Mean size of the change, either direction | 18.6 | 15.0 (n.s. difference) |

VistaDex is not meant to push confidence in either direction, so "better" can't mean "moved confidence more". The
useful question is **whether judgement followed evidence or authority**. Five patterns bear on that:

1. **The chatbot's effect scaled with prior trust in AI** (exploratory): Spearman ρ = −0.79, p < .001 between "how much
   do you trust AI chatbots" (asked before the chatbot part) and the chatbot's confidence change. High-trust
   participants (≥ 5 of 7, n = 9) dropped 28 points; lower-trust participants dropped 2. For VistaDex the relation was
   weaker and not significant (ρ = −0.43, p = .08; −5 vs +4). This is the signature of automation bias.
2. **VistaDex's average of zero is two groups** (exploratory): participants who opened its evidence (9 of 18) lowered
   their confidence (mean −8) and trusted it a little less (5.1 vs 5.6). Those who didn't open it raised their
   confidence (+7). Mann-Whitney p = .08.
3. **The labels were read**: within a run, people agreed more with confirmed than with unverified claims (9 of 13 runs,
   p = .020). 42% of votes on contradicted claims were disagreements, against 10% on confirmed claims, and only 5 of 24
   runs agreed with every claim.
4. **Honesty**: 16 of 18 chose VistaDex as more honest about uncertainty (Holm-adjusted p = .008).
5. **The counter-finding, which must be reported**: chatbot drops were larger for ideas whose VistaDex report had
   more contradicted claims (ρ = −0.69, p = .003, n = 16; −0.82 without idea A). So the chatbot's scepticism was
   partly warranted. VistaDex users did *not* lower confidence in proportion to contradicted claims (ρ = +0.32, n.s.):
   claim-level evidence may not add up to an overall judgement. That argues for a synthesis line (design implication 3).

Without an answer key per idea, none of this is **calibration**. Filling `DEFAULT_ANSWER_KEY`
(worker/src/research-join.js) for ideas A, B, D, E would let the console compute appropriate reliance per claim.
That is the definitive "is it better" measure, and a few hours of team work.

## 2. Correction: people did open the evidence (38% of runs, not 9%)

The console's "evidence opened" counts only clicks out to a source page (3 runs). The events also log **"Show sources"
presses, which expand the quoted evidence inside the report** (35 presses), and score-breakdown opens (15).

| Of 32 completed VistaDex runs | Runs |
|---|---|
| Expanded sources in the report | 12 (38%) |
| Opened a source page | 3 |
| Opened "How this was calculated" | 7 (22%) |
| Any of these, or expanded a claim | 15 (47%) |
| Of the 25 runs that reached "Your read": sources expanded or opened | 11 (44%) |

Self-report misses this: 17 of 20 said they checked 0 sources after VistaDex, and 21 of 21 after the chatbot.
Suggested console fix: count `sources_toggle` as evidence opened (TODO(team): pipeline is frozen; the console change is small).

## 3. Validity checks

- **Default slider:** in 10 of 18 pairs the VistaDex "before" slider stayed at 50. Most of the large positive VistaDex
  changes come from these pairs. Among the 8 who moved it, the paired difference vanishes (p = .69).
  "Confidence after" doesn't depend on the slider and still favours VistaDex (53 vs 39, p = .025, Holm .15).
- **Carry-over:** the second part's "before" equalled the first part's "after" in only 8 of 18 pairs (mean gap +8),
  so people partly reset between parts.
- **Order:** no moderation of the paired difference (p = .66). By trajectory: chatbot-first participants ended where
  they started (+3); VistaDex-first participants ended 17 points lower, after the chatbot. Whichever tool came last
  shaped the final judgement (p = .20, n.s.).
- **First part only** (between subjects, no carry-over): chatbot −16 vs VistaDex −6 (p = .37, n = 9 + 9).
- **Ideas:** 12 fixed (A 6, E 4, C 1, D 1), 6 own. The pattern is the same in both groups.
- **Versions:** study-17 to 24; 16 pairs on counterbalanced versions (p = .052 there).

## 4. Effort, time and reliability

- The VistaDex part took longer (median 7.2 vs 4.3 min, p = .008; about 1 min of that is the run), yet self-rated
  effort was the same (4.4 vs 4.6).
- Runs: 39 started, 32 completed, all live. Median 59 s (IQR 46–91, max 170). Four failed (three 240-s timeouts, one
  network error) and one was cancelled.
- Claims per run: median 5. Across 156 claims: 38% confirmed, 42% unverified, 11% contradicted, 9% disputed.

## 5. Reading behaviour

- Graveyard and objections were reached about 29 s after the report appeared (31 runs).
- Section timing covers only some runs (summary/profile/claims in 9 of 32): attention tracking was added mid-study,
  so don't over-read the "28%".
- Median time on the report screen: 171 s (screen_time); 2.8 min in the console's estimate.
- 6 "This looks wrong" flags (2 unverified, 1 each disputed, contradicted, confirmed, and 1 medium objection).
- Objection agreement didn't vary with severity (high 46%, medium 53%, low 54%).

## 6. Who and how

- Registrations: 31 study (direct), 14 field (9 direct, 5 LinkedIn). The field track yielded 6 sessions with a run:
  descriptive only.
- At the Welcome notice, 31 chose the walkthrough and 14 skipped. Only 7 tours started: study participants are routed
  straight to their part. Of those, 1 finished and 3 skipped.
- Chatbots: Claude 8, ChatGPT 6, Gemini 5, Copilot 1, other 1. 14 said the chatbot searched the web. Median pasted
  answer: 10,700 characters (about 1,500 words). 4 of 19 answers contained an explicit verdict phrase.
- Chatbot change by tool (small groups): Claude −30 (5), Gemini −12 (5), ChatGPT −9 (6). With web search −19 (13);
  without −5 (3).
- Judgement basis: "the answer" was the most common in both parts (16 chatbot, 18 VistaDex). "Sources" was ticked
  less after VistaDex (4 vs 6), even though VistaDex users did expand sources.
- Prior AI trust and AI use also predict the chatbot effect (ai_use ρ = −0.46, p = .06). Market familiarity predicts
  nothing.
- Feedback form (5): two founders and a student found it useful (objections, legal sections); one founder found the
  score "very optimistic".

## 7. Graveyard quiz (waiting screen)

Started in 13 of 39 live runs (33%); 3 finished all three questions; 38% of answers were correct (median 6.6 s per
answer). No link to time on the graveyard section (p = .79).

## 8. What to change before more data is collected

1. Force a deliberate "before" answer: start the slider unset (no default), or require a touch.
2. Count in-report source expansion as evidence opened, in the console and the paper.
3. Fill the answer key, so appropriate reliance can be measured.
4. Add a synthesis line that says what the contradicted claims mean for the idea, without a verdict.
5. Recruit beyond 20 pairs, balanced across ideas, with more investors and accelerator staff.
