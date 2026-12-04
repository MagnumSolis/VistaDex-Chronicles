# VistaDex blog: writer's guide

Dec 1, 2026 · Lakshit Tanwar. Live version: [Claude Doc](https://claude.ai/artifact/N5xDFBrsKrtRxmyKf8WM2h).

## Who writes what

Two writers, about 1,300 words each. Lakshit takes the study plus the opening and close; Aditya takes the build plus what broke. Whoever finishes first stitches the post and runs Pangram on the whole thing.

| | **Lakshit**: the study, the opening and the close | **Aditya**: the build and what broke |
| --- | --- | --- |
| Sections | 1. Title and opening (150, write last) | 2. Why we built it (250) |
| | 5. How we tested it (350) | 3. What we built (400) |
| | 6. What we found (600) | 4. What we threw away, and what broke (400) |
| | 8. What's next, links, credits (150) | 7. What this doesn't show + lessons (350) |
| Words | about 1,250 | about 1,400 |
| Figures | Fig 2 study flow, Fig 3 confidence, Fig 4 preferences | Fig 1 pipeline, Fig 5 report screenshot |

Why this split: sections 5 and 6 share one set of numbers, so one person keeps them consistent. Sections 2 and 4 are Aditya's own idea search and backend fixes. The opening is written last, once the results exist.

## What you need

The post is due Tue 1 Dec by EoD.

- [ ] **One shared Google Doc** with the eight section headings below, so the version history shows your writing.
- [ ] **This guide**, open next to it.
- [ ] **Pangram credits.** About 2,600 words needs about 26 credits; the team account has about 12 left. Each writer can make a free Pangram account (20 credits) and check their own sections.
- [ ] **What the Google Form wants**: a link, an uploaded file or pasted text. It decides the figure format.
- [ ] **Team answers:** the group ID; everyone's role for the credits line; how GikaGraph is described; whether the GitHub link goes in (the repo is public).
- [ ] **One screenshot of a real report** from the pitch edition (`vistadex-app.pages.dev/#edition=pitch`), which records nothing.

## How to use this guide

Everything here is a point to make, not a sentence to copy. Write each point the way you'd explain it to a friend in the lab.

- **Don't open the AI or humanized drafts while you write.** Their phrasing sticks, and Pangram catches it. Use them only afterwards, to check a number.
- **Answer the "Only you know" questions.** Real details are what make this read like the ART·E post.
- **Copy numbers exactly.** They come from the research console (30 Nov, test codes excluded) or the repo.
- **Voice:** "we", short paragraphs, honest about what broke. Jokes and asides are welcome.
- **Avoid:** Grammarly or Docs "rewrite"/"improve" buttons, any humanizer or AI-cleanup dictation, pasting from a chatbot. Spell-check and plain voice typing (e.g. Handy) are fine.

## Section by section

### 1. Title and opening (Lakshit, write it last)

**Job:** the payoff in ten seconds, like ART·E's two bold numbers under its title.

- Title idea: the surprise. People were shown the evidence and mostly didn't look.
- One line on what VistaDex is: checks a startup idea claim by claim, source behind every verdict.
- One line on the test: 18 people, same idea, their own chatbot vs VistaDex.
- Two bold numbers: **16 of 18** said VistaDex was more honest about what it didn't know; **3 of 20** opened any source.
- One line on what the post covers.

**Only you know:** what did you expect before the data came in? Were you surprised?

### 2. Why we built it (Aditya)

**Job:** the problem, through your own experience.

- Over the semester an AI assistant kept telling you an idea was new: approval-fatigue monitoring for AI agents, chip-design AI, AI red-teaming as a service, an AI idea validator.
- An hour of searching found companies already doing each: ChipAgents (over $130M raised) and Synopsys; HackerOne, Lakera, Confident AI; Preuve AI, IdeaProof, ValidatorAI (some since 2022).
- The answers weren't wrong-looking: fluent, confident, nothing to check.
- The course idea: trust calibration (how much you trust an answer should match how good it is).
- Our brief: Project 14, trust-calibration signals for AI assistants.
- The question we picked: is this startup idea new, and is it worth building?

**Only you know:** which idea you actually got excited about; how it felt finding the competitor; which chatbot it was.

### 3. What we built (Aditya)

**Job:** a simple picture of the system, like ART·E's three tools.

- Input form: title, pitch, problem, solution, moat, target markets.
- Output: one long page with every claim, what the web says about each, shut-down startups that tried something similar, and the arguments against.
- Four stages: split into claims (rules first, an LLM only for what rules can't type); check each claim (fetch pages, quote them word for word, count independent websites); match the graveyard; the Objector.
- The rule: models read and argue, code decides.
- The four statuses:
    - **Confirmed:** 2 or more independent websites support it, none contradict it.
    - **Contradicted:** 2 or more contradict it, none support it.
    - **Disputed:** sources on both sides.
    - **Unverified:** anything else, including no evidence, one source or a provider failure.
- "Confidence" means a count of sources, never the model's opinion of itself.
- Graveyard: **1,017** shut-down startups, each confirmed by 2 independent pages, checked by machine, new entries every 6 hours.
- The Objector: a second, stronger model that may only argue against; approving lines are filtered out in code. Why: models tend to agree with whoever asks.
- Stack: React on Cloudflare Pages, a Cloudflare Worker, D1 for study data, MongoDB Atlas for the graveyard. Mistral for extraction and objections, Groq as fallback, TinyFish for search and fetching.
- A run takes about 20 seconds to over a minute.
- Cost: one line if you know the real monthly figure (ART·E gives about $80).

**Only you know:** the hardest part of getting quotes to match the page word for word; one claim that surprised you.

### 4. What we threw away, and what broke (Aditya)

**Job:** the most memorable part, like ART·E's reward-hacking story.

- Earlier ideas: a handheld device for technicians to record repair demos for apprentices, then a claim checker for enterprise documents with a six-condition study.
- Dropped the claim checker on seeing GikaGraph (co-organiser of the APPCAIR JAW 2026 hackathon we won) already ships per-requirement confidence with cited evidence. Kept what kept proving itself: AI calling ideas new when they weren't. *(Confirm the framing.)*
- **It "confirmed" the founder's own product:** "the app charges ₹99 a month" matched Google Play Pass at ₹99; "splits rent and bills" matched a UK bills service. Fixed 28 Nov: own-product claims dropped, every search includes the idea's markets.
- **One study idea never finished:** the mock-interview idea took **388 s** against a **240 s** browser limit; retired, data kept apart, replaced. The server now stops at **150 s** and marks the rest unchecked.
- **Waiting:** a progress bar plus a 3-question quiz on famous shutdowns (Vine, Juicero, Quibi).
- **A test code nearly made a result:** on 28 Nov, p = **0.047** for confidence change, but it counted a team test code; without it, **0.094**. Plus codes typed as "Its P50", and two people given the same code a minute apart. All fixed and logged.
- **The score:** none at first; added in October with every input one tap away; in November a "Before you rely on this" note moved above it (Amershi et al.'s human-AI guidelines).

**Only you know:** how you found each bug, and what you said when you did.

### 5. How we tested it (Lakshit)

**Job:** a method a non-expert can follow.

- Two questions: does a report that shows its evidence change judgement differently from a chatbot, and do people open the evidence?
- Within-subjects: everyone judges the same idea twice, with their own chatbot and with VistaDex; each person is compared with themselves.
- Counterbalancing: odd codes start with the chatbot, even codes with VistaDex. The first few participants all did the chatbot first.
- Chatbot part: one fixed prompt, full answer pasted back. Tools used: Claude 7, ChatGPT 6, Gemini 5, Copilot 1, other 1.
- Ideas: a short list with planted checkable claims; participants could bring their own. Show one as an example: the flatmate bill-splitter (₹99/month; "no app handles this"; "$20B rental market"; "30 housing societies in Bengaluru"), and say which claims are checkable.
- Measures: confidence 0–100 before and after; trust, usefulness, "helped me see what to verify" and effort on 1–7; sources self-reported; evidence links actually opened; agree/disagree per claim; six head-to-head questions.
- Analysis: Wilcoxon signed-rank; primary measure fixed in advance (confidence change, VistaDex minus chatbot); Holm correction for the rest; p under 0.05 as the usual bar.
- Ethics: nothing recorded before consent, no names stored, data deletable, team test sessions excluded.

**Only you know:** how you recruited people; anything that went wrong in a session.

### 6. What we found (Lakshit)

**Job:** the results, honestly sized. One short subheading per finding.

- **Sample:** 28 registered, 20 finished each part, **18 complete pairs**, last week of November. Order made no measurable difference (Mann-Whitney p = 0.66).
- **Confidence (H1):** after the chatbot, 13 of 18 less sure (median −15). After VistaDex: 7 down, 7 up, 4 same (median 0). Paired: VistaDex a median 10 points higher, p = 0.033. Figure 3.
- **The caveat:** 10 of 18 never moved the VistaDex "before" slider (it starts at 50). With the 8 who did, p = 0.69. Safer claim: confidence after was 53 vs 39 out of 100, p = 0.025.
- **Trust and honesty (H5):** trust 5.3 vs 4.7 out of 7, p = 0.036, not after correction. Honesty: 16 of 18 chose VistaDex, p = 0.001, survives correction. Figure 4.
- **The main finding (H2):** 3 of 20 opened any evidence; median reading time under 3 minutes. 16 of 18 based their judgement on "what the tool said", only 4 on "sources I opened"; 2 claimed sources they never opened. Name it: verification substitution, feeling surer while checking less. Echoes Kim et al. (CHI 2025).
- **Pushback (H3):** accepted 76% of "confirmed" (29/38), 60% of "contradicted" (6/10), 55% of "unverified" (24/44). 17 of 24 read "unverified" as honest uncertainty.
- **What chatbots missed (H5):** 73% of the claims, but only 13% of competitors and 7% of shut-down startups; 1 answer in 5 gave a verdict.
- **H4** (does opening evidence change confidence?): too few openers (3) to say.

**Only you know:** the moment you saw the 3-of-20 number; any line a participant wrote that stuck.

### 7. What this doesn't show, plus lessons (Aditya)

**Job:** limits stated plainly, then advice a reader can use.

- **Limits:** 18 pairs is small. Confidence change isn't calibration (the answer key is empty). Untouched sliders. Mostly students and early founders, not accelerator staff and VC analysts. Each person's chatbot was different, and pasting strips links. The app changed during the study. Reports are live. The graveyard isn't hand-checked.
- **Lessons:** test against what people already use; log what people do, not just what they say; read the raw rows before trusting a p-value; let code decide and models argue; showing sources isn't the same as people reading them.

**Only you know:** what founders and investors you spoke to said about how they actually check ideas.

### 8. What's next, links, credits (Lakshit)

- Fill the answer key and report appropriate reliance.
- Test putting the deciding quote inline next to each status.
- Recruit the people it's for: 20+ pairs with accelerator reviewers and investors.
- Sentence embeddings for graveyard matching.
- Links: [vistadex-app.pages.dev](https://vistadex-app.pages.dev/); GitHub if the team agrees.
- Credits: BITS F364 Human-AI Interaction, BITS Pilani, Prof. Siddharth Mehrotra; names and roles; the group ID.

## Figures

| Fig | Shows | Status | Owner |
| --- | --- | --- | --- |
| 1 | The pipeline | Drawn | Aditya |
| 2 | The study flow | Drawn | Lakshit |
| 3 | Confidence change per person (`data/confidence-change-pairs.csv`) | Drawn | Lakshit |
| 4 | The six head-to-head questions (`data/comparison-preferences.csv`) | Drawn | Lakshit |
| 5 | A real report with 3 numbered callouts | Needs a screenshot | Aditya |

Write captions yourselves, one line stating the finding, plus alt text.

## Before you submit

- [ ] Stitch by hand: "we" throughout, the same names everywhere, repeats cut.
- [ ] Check every number against this guide.
- [ ] Pangram each section, then the stitched text; rewrite anything flagged in your own words.
- [ ] Reader review with the course feedback prompt; make the changes yourselves.
- [ ] Rubric: stakeholder problem, why this approach, trade-offs, how it was tested and its weak spots, day-to-day feasibility.
- [ ] Submit through the [Google Form](https://forms.gle/3JgCt6P2fQxEv3qEA) by EoD.
