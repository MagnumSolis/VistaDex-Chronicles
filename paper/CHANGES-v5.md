# Paper v5 draft (14 Dec 2026): what changed and why

Branch `paper/v5-draft`, built on `paper/v4-lakshit` at `f26e895`. A draft for Lakshit to review; not merged anywhere.
Plan: `paper/PLAN-v5.md`, Part 1. The CHI build (`main-submission.pdf`) still ends on page 4.

## 1. Ethics statement (Participants)
- Course build: new **Ethics** paragraph. The study was part of the BITS F364 course project and was not reviewed by an
  ethics committee; participants were adults, recruited from the authors' peers and professional contacts, took part
  voluntarily and were not paid; they saw a data-collection screen and gave consent before anything was recorded, and
  could withdraw; data kept 12 months under a random identifier, only the project team can access it.
  ("project team", not "authors", because Kushagra, who is not an author, has a coding sheet with the answers.)
- CHI build: one sentence with the same facts, without naming the university (anonymous).
- The red TODO is gone.

## 2. Reframe: exploratory, firm findings first
- Abstract (course): "exploratory"; leads with the chatbot lowering confidence, chatbots naming few competitors (12%)
  and shut-down startups (8%), and agreement following the label (78% vs 49%). The VistaDex/H1 result is one clause:
  "a difference between the tools was not established". Under 200 words.
- Abstract (CHI): adds "exploratory" only.
- Introduction (course): the key-findings paragraph says the study is exploratory and lists the firm findings first.
- Design and analysis (course): the study as a whole is exploratory (effect sizes with intervals, p-values as signals);
  some participants ran more than one idea, so run counts exceed participants; every participant who completed both
  parts was kept.
- Results RQ1 (course): split into three findings in this order: "The chatbot lowered confidence", "Chatbots raised
  the obvious claims but rarely the specific leads" (moved up from the end of RQ1), "A difference between the tools is
  not established" (the slider caveat, H1 read as before).

## 3. Stakeholders (course build only)
- New Section 3 "Stakeholders and Requirements": who is affected; what three stakeholders said (anonymised:
  an AI startup founder, Sep; an investor at an Indian VC firm, Oct; a core member of the university's
  entrepreneurship cell, Nov); the requirements, now R1-R6; the literature-to-requirements paragraph (moved here from
  Related Work); "What we did not change".
- New requirement **R6**: keep the graveyard growing without a paid data feed, two independent sources per entry.
  It came from the founder's question and is answered by the agent fleet (also added to the System description).
- The investor's view is stated plainly: he would not use it as an investor; pitches don't break cleanly into claims;
  he suggested a due-diligence tool (healthcare, insurance).
- The entrepreneurship-cell member: investors back founders more than ideas; suggested serial founders.
- Discussion: R6 added to "Did VistaDex meet its requirements?" and Table 3; new paragraph "Requirements revisited:
  who is the user?" keeps the target user as an open question (two suggestions, pulling in different directions).
- Introduction: the old "Stakeholders and requirements" paragraph is replaced by a two-sentence pointer to Section 3.
- This replaces the 10 Dec decision to leave stakeholder conversations out (superseded by the 12 Dec plan).
- Not yet in: Richeek's stakeholder notes.

## 4. Open-answer coding
- Aditya's coding sheet is in (21 answers). Richeek's and Kushagra's were still empty when this draft was built.
- `paper/coding/codes.csv`: theme labels only (answer ID, coder, main theme, second theme). No answer text; the IDs
  are the shuffled sheet IDs and cannot be joined to participants. coder1 = Aditya, coder2 = Richeek, coder3 = Kushagra.
- `paper/scripts/coding.py` -> `paper/generated/coding.tex`: theme counts (coder1) and, once two or more coders are in,
  percent agreement, Cohen's kappa (coder1 vs coder2), Fleiss' kappa and Krippendorff's alpha. Tested with fake data.
- The text switches automatically on the number of coders: with one coder it says one team member coded the answers
  against themes first drafted with AI help (a limitation); with more it reports agreement; Kushagra is thanked in the
  acknowledgements only if his sheet is in.
- Results RQ1 (course): "7 of 9" usable answers after the chatbot gave a verdict; "3 of 4" after VistaDex named what
  to look into. Appendix C table rebuilt from the macros, counted per answer, with the question wording and the
  "No usable content" rows. The AI-drafted first pass is now disclosed (caption, limitations, acknowledgements).
- **To add a sheet when it comes in:** download it as .xlsx, append its rows to `coding/codes.csv` with coder2 or
  coder3, run `python3 scripts/coding.py`, then `./build.sh both`.

## 5. Limitations and future work (course build)
- Limitations: sample recruited from our own networks; some participants ran more than one idea; coding by one team
  member (or by team members, not independent researchers) against AI-drafted themes; stakeholder input is three
  informal conversations, not an interview study. No answer key and "participants knew we built it" were already there.
- Future work: three directions (answer key labelled by two people; making evidence part of reading; a study with
  serial founders and due-diligence teams).

## 6. Small fixes
- Appendix A table printed the primary median as +18 while the text says +17.5; `stats.py` now prints it with the same
  rule as the macro, and `generated/robustness.tex` was changed to match (re-running needs the data export).
- "p =< .001" in the Appendix A caption and text now reads "p < .001".
- Acknowledgements: thank the three stakeholders; the AI statement now includes the first draft of the themes.

## 7. Richeek's coding added (15 Dec)
- coder2 (Richeek) added to `coding/codes.csv`: the two coders agreed on the main theme for 18 of 21 answers (86%),
  Cohen's kappa .82, Krippendorff's alpha .83. Disagreements: A02 (next steps vs verdict), A04 (verdict vs no usable
  content), B05 (no usable content vs other). Counts in the paper stay Aditya's. Kushagra's sheet still empty.

## 8. Lakshit's review answers and Richeek's stakeholder notes (15 Dec)
- Ethics: "kept for 12 months under a random identifier" was wrong and is removed. Now: no names are stored with the data,
  and only the project team, who hold the research console's access token, can read it. Consent and withdrawal confirmed.
- Founder paragraph: Product Hunt removed (he named Tracxn and Crunchbase only). R6 "without a paid data feed" confirmed
  (TinyFish agents, free for students). VC paragraph wording confirmed.
- Section 3 (4): six short reactions from Richeek's outreach (someone at a global consulting firm, someone at a large
  Indian bank, four startup founders), anonymised. Intro pointer, Discussion (readability, score breakdown, similar
  tools), limitations and acknowledgements updated to match.
- Appendix C caption (course build): the theme labels and the coding script are in the repository.

## 9. Final checks (15 Dec)
- Abstract (course) trimmed to about 200 words. All citations resolve; no undefined references; CHI build has no names,
  university or repo link; no "Adi"; CHI body ends on page 4.

## 10. External review fixes (15 Dec, approved by Lakshit: items A-D)
- **Wrong number 1:** "evidence opened in 44%" also counted the score breakdown and claim expansion. Now "sources opened
  in 13 of 36 runs (36%)" (`RunsSrcOrLink`, `PctSrcOrLink`).
- **Wrong number 2:** "19 of 22 reported checking none" was the telemetry count of runs with no source-page click
  (`condition_ended.verified_sources`), not a self-report. The survey answer is used now: 13 of 20 said they checked
  no sources after VistaDex (9 of 20 after the chatbot); 5 of the 9 who opened evidence said none; all 3 who clicked
  through to a source page said 3+. The claim that expanding a quote "did not count as checking for them" is removed.
  New macros in `stats.py`: SelfRep*, InspSaidNone, Clicked*, NotInspSaidSome; old ones renamed RunsNoSrcPageVd/RunsEndedVd.
- **Overclaims softened:** H4 (p = .085) as an uncertain association; slider caveat extended to every VistaDex change
  score; "read but not weighed" -> "no clear link with overall confidence"; H1 "not established" everywhere; VistaDex's
  own trust correlation reported (rho = -0.45, p = .048), "automation bias" claim removed; "scepticism partly warranted"
  removed; investor questioned the mechanism too; "no verdict" -> "a score that can be broken down but no go/no-go
  verdict"; Table 3 (R3 Mostly, R4 corrected, R5 Yes by design, R6 growth 1,045 -> 1,055); Table 4 no longer
  "pre-specified"; conclusion, daily use, order effect and PaperTrail sentences reworded.
- **Added:** threats (label accuracy not measured; prompt asked for risks; fixed and own ideas pooled); privacy line
  (idea text goes to the hosted models; open answers shared with an AI assistant for themes); one sycophancy sentence;
  "preference questions" instead of "forced choice"; which run was analysed; 3 runs left no result in the log.
- **Small/reference:** 7/56 now 13% (round half up); "marks a claim confirmed or contradicted only when...";
  Otis title "Generative Artificial Intelligence"; Si et al. DOI and pages; Vasconcelos/Fok "mainly when", Kim
  "first-person uncertainty", R5 cite now Passi & Vorvoreanu as our reasoning.
- CHI build: short versions of the RQ2/RQ3 findings so it still ends on page 4.

## 11. Kushagra's coding added (15 Dec)
- coder3 (Kushagra) added to `coding/codes.csv`. All three agreed on the main theme for 15 of 21 answers (71%),
  Fleiss' kappa .75, Krippendorff's alpha .76 (coder1 vs coder2 alone: 86%, Cohen's kappa .82). Disagreements: A02, A04,
  A07, A10, B05, C05. Counts in the paper stay Aditya's. Kushagra is thanked in the acknowledgements (course build).

## 12. Second review, must-fix items (15 Dec)
- Coders described as "two authors and a third member of the project team"; alpha .76 marked "acceptable only for
  tentative conclusions"; acknowledgements thank Kushagra as a member of the project team and the third coder.
- Ethics: only the project team can access the research console; the open answers were also shared, without names,
  with an AI assistant to draft the themes.
- Discussion: causal "trust in AI shaped..." removed; the sycophancy sentence now refers to confidence falling.
- Wording: "Confidence fell after the chatbot"; "a score but no go/no-go verdict" (intro, conclusion); "no clear link
  ... after VistaDex"; "agreement differed by claim label"; requirements "met or mostly met", R5 "no go/no-go verdict
  is shown"; slider caution also covers the prior-trust link.
- Layout: "member of the entrepreneurship cell" (no overfull line). CHI build still ends on page 4.

## 13. Longer course report and code read-through (15 Dec, approved by Lakshit)
Course build only, 9 -> 11 pages (the instructor's mail: no page limit, 12-15 pages was the average). The CHI build's text is unchanged.
- **Header:** "BITS F364 Human-Computer Interaction, Final Report, December 2026" and a short running title; the CHI build keeps its own.
- **Added:** similar tools (Related Work; their public pages read 15 Dec, not tested); a worked example of the Figure 1 idea; how the
  score is worked out (Table 1); where the graveyard comes from; study versions and what they mean for the data (Table 2);
  "Could something simpler do the job?" (Discussion); Appendix D with the chatbot prompt, the fixed ideas and the questions, word for
  word from `web/src/study/`.
- **New script:** `paper/scripts/materials.mjs` -> `paper/generated/materials.tex`: score weights, the Figure 1 sample's score and the
  graveyard's sources, read from the code and the committed snapshot (29 Nov: 747 of 1,014 entries from Loot Drop).
- **Corrected after reading the code:**
  - The preference called "more accurate" asked "Which made it clearer which claims about the idea are true or false?". Text and
    Figure 4 label changed (label also in `make_figures.py` and `stats.py`; same counts).
  - The sources question after VistaDex asked about opening evidence links, after the chatbot about opening sources or looking
    anything up. RQ3, Introduction and Discussion reworded; the two counts are no longer compared.
  - The graveyard was seeded from Loot Drop, then kept growing by the agents; checks are automatic and some entries are wrong.
  - "Unverified" answer no longer misquoted; "after" and rating sliders also started at their midpoint (limitation).
  - Ethics: the server's technical log holds claims taken from the idea text; the consent screen did not mention sharing the open
    answers with an AI assistant.
- **For the CHI version (not changed yet):** it still says "more accurate" and "said they checked none", and
  `fig-votes-prefs-595` still has the old label. Fix both before 21 Jan.

## 14. Final read-through fixes (15 Dec, approved by Lakshit)
Course build only, still 11 pages; the CHI build's text is unchanged.
- Abstract: "20 participants, mostly students" (one person gave no role, so "students, founders and investors" adds up to 19).
- Discussion: the case for VistaDex rests on how it treats evidence, not on sourced reports or a graveyard, which other tools also have
  (it contradicted the new similar-tools paragraph); heading "Showing evidence may not be enough."; "Four simpler options are worth
  weighing" instead of "We considered four alternatives".
- Table 2, version 21: "Long runs end in a report instead of failing" ("Fewer failed runs" was not measured).
- Appendix D: every participant "was given" the same prompt.
