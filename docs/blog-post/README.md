# F364 blog post: what was done (30 Nov – 1 Dec 2026)

The BITS F364 blog post about VistaDex is due **Tue 1 Dec 2026, EoD**, via [the course Google Form](https://forms.gle/3JgCt6P2fQxEv3qEA). This folder holds everything prepared for it so far. **None of it is ready to submit as is**: the text that goes in has to be written by the team (see "Where things stand").

## Files

| File | What it is |
| --- | --- |
| `01-writing-plan.md` | The plan: ground rules, the ART·E pattern, outline and owners, figures, writing method, drafting prompt, final checks |
| `02-ai-draft.md` | The full blog post as drafted by an AI from the study data and the repo. The **facts source** for the team's rewrite |
| `03-humanized-draft.md` | The same post after a humanizer pass and a fact-fix pass. Pangram still flags it as AI |
| `04-writers-guide.md` | The writer's guide: who writes what, and the points, numbers and figures each section must carry |
| `data/confidence-change-pairs.csv` | Per-participant confidence change, chatbot vs VistaDex (Figure 3) |
| `data/comparison-preferences.csv` | The six head-to-head questions (Figure 4) |

The same three documents, with the four figures drawn, live as Claude Docs (shared by Lakshit): [writing plan](https://claude.ai/artifact/F77UmFBuM6GTWhi5r8qJBf) · [AI draft](https://claude.ai/artifact/GUX1YnDviBYHERhSxYh4Dm) · [humanized draft](https://claude.ai/artifact/7xXgTVR1oBXPGrXwvQ7wVV).

## Where things stand

1. **The rule.** Prof. Mehrotra's 22 Nov Nalanda post: the blog must be written by the team, judged by 3 faculty plus AI detectors. In person he confirmed that raw chatbot text is not allowed but humanizer output is.
2. **The humanizer did not get past Pangram.** Results are below. The route left is for each owner to rewrite their section in their own words, using `02-ai-draft.md` for facts, structure and numbers, then run Pangram on what they wrote.
3. **Who writes what:** Lakshit (opening, How we tested it, What we found, What's next) · Aditya (Why we built it, What we built, What we threw away and what broke, What this doesn't show + lessons). About 1,300 words each. Details in `04-writers-guide.md`.

## AI-detection results (Pangram)

Checked on 30 Nov 2026 on a free Pangram account (20 credits; 1 credit per 100 words).

| What was checked | Words | Pangram verdict |
| --- | --- | --- |
| "What we found", humanized (Balanced setting) | ~660 | **AI**: "This text appears to have been paraphrased or rewritten"; the whole section highlighted, 6 paraphrased segments |
| One paragraph re-humanized at the strongest ("Max") setting | ~90 | **Mixed: mostly AI-generated**. Only the first sentence read as human |

- Other sections were not checked; after these two results, more credits would not have changed the conclusion. About 12 credits are left on the account.
- The Max-setting rewrite also changed facts ("two people" became "some participants", and the Kim et al. finding was dropped).
- Pangram's own site says it detects text "even after it has been 'humanized'". These results agree.

## Humanizer pass (what was done and what it broke)

- Tool: [HumanizeAI.pro](https://www.humanizeai.pro/), free tier, no account. The free tier returns only about 200 words cleanly and scrambles the rest into random letters, so the post was run in ~25 chunks of about 120 words.
- It changed meaning in about **50 places**, all fixed back by hand-picked minimal edits. Examples: "they preferred VistaDex" (they trusted it more), the Objector called "a counterexample to the model's hypothesis", GikaGraph's name dropped, "AI telling us an idea was new when it wasn't" lost its "wasn't", "the trust finding is not significant" (it is significant before correction, not after), "Comparing participants to each other" (it is each person with themselves).
- Leftover stiffness the reader review flagged: "an unintentional repetition of the same experiment again and again", and "subjects" / "participants" / "individuals" used interchangeably.

## Study results used in the post

From the research console's live analysis, read on 30 Nov 2026, test codes excluded. Study design: within-subjects, each participant judges one idea with their own chatbot and with VistaDex in alternating order (odd codes chatbot first), paired Wilcoxon signed-rank, Holm correction for secondary measures.

| Result | Number |
| --- | --- |
| Sample | 28 registered, 20 finished each part, **18 complete pairs** |
| Order effect | none measurable (Mann-Whitney p = 0.66) |
| Confidence change after the chatbot | 13 of 18 lower, median −15 |
| Confidence change after VistaDex | 7 down, 7 up, 4 same, median 0 |
| Paired difference (primary) | VistaDex a median 10 points higher, p = 0.033 (14 non-zero pairs) |
| Caveat | "before" slider untouched at 50 in 10 of 18 VistaDex parts; with the 8 who moved it, p = 0.69 |
| Confidence after | 53 vs 39 out of 100, p = 0.025 |
| Trust (1–7) | 5.3 vs 4.7, p = 0.036, not significant after Holm |
| More honest about what it didn't know | **16 of 18** chose VistaDex, p = 0.001 (survives correction) |
| Opened any evidence link | **3 of 20** |
| Judgement based on "what the tool said" | 16 of 18 (only 4 on "sources I opened"); 2 claimed sources they never opened |
| Accepted VistaDex verdicts | confirmed 76% (29/38), contradicted 60% (6/10), unverified 55% (24/44) |
| Read "unverified" as honest uncertainty | 17 of 24 |
| What chatbots covered | 73% of the claims, 13% of competitors, 7% of shut-down startups; 1 answer in 5 gave a verdict |
| Chatbots used | Claude 7, ChatGPT 6, Gemini 5, Copilot 1, other 1 |
| Appropriate reliance | not reported: the answer key in `worker/src/research-join.js` is still empty |

Other facts in the post: graveyard of 1,017 entries (`worker/data/graveyard.json`, 30 Nov export); Idea C took 388 s against a 240 s client limit and was retired, with runs now capped at 150 s; a test code briefly turned p = 0.094 into p = 0.047 (28 Nov); own-product claims fixed on 28 Nov (study-23); ChipAgents' funding about $134M ([Quartz](https://qz.com/chipagents-series-a2-funding-nvidia-partnership-072926)).

## Reader review (course feedback prompt)

Run on the humanized draft.

- **Understandability:** clear arc (result, problem, system, what broke, study, limits). The results section is dense with p-values.
- **Language:** mostly plain with leftover humanizer stiffness; ten wording and fact problems fixed.
- **Simplicity:** no unnecessary depth; the four statuses read better as a list.
- **Visuals:** the diagrams and preference bars work. Biggest gap: **no screenshot of a real VistaDex report**.
- **Overall:** strong, surprising headline and candid "what broke" stories; heavy middle in the results.

## Checked against the ART·E post

Read from OpenPipe's archive on 30 Nov. Our draft now copies its two bold headline numbers, a real data example (one study idea as participants saw it), and a numbered tips list ("Lessons you can use"). Missing: a one-line cost figure, and the post's personal, joking voice, which the team's own rewrite should bring.

## Still to do before submitting

- [ ] Each owner rewrites their section in their own words (facts from `02-ai-draft.md`) and adds two specifics only they know.
- [ ] Pangram the stitched text; rewrite anything flagged by hand.
- [ ] Add a screenshot of a real report (pitch edition) and export the four figures from the Claude Docs.
- [ ] Confirm the roles line (the README says Lakshit is UI/UX), the GikaGraph framing in the origin story, whether the repo link stays, and the group ID.
- [ ] Submit through the Google Form by EoD.
