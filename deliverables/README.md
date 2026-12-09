# VistaDex — final deliverables, results and findings

**Evidence Before Judgement: How People Use an Evidence-Linked Idea Screener Compared with AI Chatbots**
Aditya Pradhan · Lakshit Tanwar · Richeek Mishra — BITS Pilani, BITS F364 Human-AI Interaction, Fall 2026
Status as of 9 December 2026. Data: Research Console export of **6 December 2026**.

This folder is the one place to start from when building any other deliverable (slides, poster, video script,
blog post, viva answers). Every number below is copied from the generated numbers behind the paper
(`deliverables/results/numbers.json` = `paper/generated/numbers.json`); **use them exactly as written** and never
round 20 pairs to "about 20" or "around 30" in the paper or slides that report results.

---

## Contents

1. [The deliverables in this folder](#1-the-deliverables-in-this-folder)
2. [VistaDex in one minute](#2-vistadex-in-one-minute)
3. [Problem, stakeholders and requirements](#3-problem-stakeholders-and-requirements)
4. [The product](#4-the-product)
5. [Design decisions and trade-offs](#5-design-decisions-and-trade-offs)
6. [Related work, and how it shaped the design](#6-related-work-and-how-it-shaped-the-design)
7. [The study](#7-the-study)
8. [Results](#8-results)
9. [Discussion: what it means](#9-discussion-what-it-means)
10. [Feasibility, ethics and society](#10-feasibility-ethics-and-society)
11. [Limitations and next steps](#11-limitations-and-next-steps)
12. [Slide-ready material: numbers cheat sheet and a 15-minute deck outline](#12-slide-ready-material)
13. [Title options](#13-title-options)
14. [Where everything lives, and how to reproduce it](#14-where-everything-lives-and-how-to-reproduce-it)
15. [Open items for the team](#15-open-items-for-the-team)
16. [References](#16-references)

---

## 1. The deliverables in this folder

| File | What it is | Use it for |
|---|---|---|
| [`paper/VistaDex-final-report.pdf`](paper/VistaDex-final-report.pdf) | **Course final report**: ACM proceedings format (sigconf, two columns), 6 pages plus appendices; includes stakeholders, R1–R5, design-rationale table, feasibility, ethics and society | BITS F364 final report (due 15 Dec) |
| [`paper/VistaDex-CHI2027-poster-submission.pdf`](paper/VistaDex-CHI2027-poster-submission.pdf) | **CHI 2027 Posters submission**: ACM review format (single column, line numbers, anonymous), body ends on page 4 | CHI 2027 Posters (deadline 21 Jan 2027 AoE) |
| [`figures/fig1-report.png`](figures/fig1-report.png) | Fig 1: a VistaDex report on the live site, with four numbered callouts | Product slide |
| [`figures/fig2-study-design.png`](figures/fig2-study-design.png) | Fig 2: the counterbalanced study design (Order A n = 11, Order B n = 9) | Method slide |
| [`figures/fig3-confidence.png`](figures/fig3-confidence.png) / `.pdf` | Fig 3: (a) confidence before/after each tool, (b) change vs prior trust in AI, (c) change by whether evidence was opened | Results slides (RQ1, RQ2) |
| [`figures/fig4-votes-preferences.png`](figures/fig4-votes-preferences.png) / `.pdf` | Fig 4: (a) agreement with the label by claim status, (b) the six forced choices | Results slides (RQ1 labels, RQ3) |
| [`presentation/VistaDex-final-presentation.pptx`](presentation/VistaDex-final-presentation.pptx) | **Final presentation**: 18 slides for the 15-minute talk (teaser and demo videos first, then about 10.5 minutes of slides), speaker notes with timings on every slide; the two video slides show stills in this export | BITS F364 final presentation |
| [`results/numbers.json`](results/numbers.json) | Every number in the paper (aggregates only, no participant data) | Checking a number before you put it on a slide |

Why the two PDFs look different: CHI requires submissions in ACM's single-column review format with line numbers
and no author names (double-blind); the two-column version is what a published paper looks like, and is the
format the course asks for.

Not in this folder:
- **Teaser (30 s) and demo (2–3 min) videos**: made by a separate session on branch `claude/great-feynman-t8ibgw`
  (`paper/video/`: scripts, plan, captions guide, and the deliverables audit `AUDIT-2026-12-06.md`). The MP4 files
  are not committed to git.
- **Older pitch deck** (business framing, pre-study): `slides/VistaDex_Pitch_Deck.pptx`.
- The live product: **https://vistadex-app.pages.dev/** (public demo; choose "Use without recording" if you are
  only showing it).

---

## 2. VistaDex in one minute

Founders, students and accelerator applicants increasingly ask AI chatbots whether their startup idea is any good.
Chatbots answer fluently and confidently, but the answer can be sycophantic, can cite sources that do not support
it, and persuades even when it is wrong. An early idea has no immediate ground truth, so the person cannot tell a
well-founded verdict from a confident one.

**VistaDex** turns the idea into checkable claims and shows the evidence for each, instead of an answer. Every
claim gets a status (**confirmed, contradicted, disputed, unverified**) that needs two independent sources, the
quotes behind it are one tap away, it lists competitors and shut-down startups as *leads to check*, it argues
against the idea as visibly as for it, and it **never says "good idea" or "bad idea"**. The only number, the
VistaDex Score, is computed in code and fully decomposable.

**We tested it against the chatbot each person already uses** (within subjects, counterbalanced, 20 complete
pairs of 30 enrolled, 23 Nov – 1 Dec 2026):

- The chatbot **lowered** confidence (56 → 41, p = .001); VistaDex **did not on average** (56 → 56, p = .75).
  Paired difference: median **+18** points, **p = .012**, r = 0.69 [0.20, 1.00]. Suggestive, not established:
  among the 10 people who moved the VistaDex "before" slider, p = .31.
- **The chatbot's effect scaled with prior trust in AI** (ρ = −0.76): high-trust participants dropped 29 points,
  the rest 2. A signature of automation bias. (Exploratory.)
- **With VistaDex, the direction depended on opening the evidence**: openers −8, non-openers +6 (p = .085,
  δ = −0.46). (Exploratory, association only.)
- **The labels were read, not rubber-stamped**: 78% agreed with confirmed claims vs 49% with unverified; more
  agreement with confirmed than unverified in 11 of 16 runs (p = .006).
- **18 of 20** chose VistaDex as more honest about uncertainty (Holm p = .002); 15 vs 3 as more accurate
  (Holm p = .038). It took longer (7.2 vs 4.3 min).
- The counter-finding: the chatbot's drops were larger when the idea really had more contradicted claims
  (ρ = −0.55), so its scepticism was partly warranted; claim-level evidence did not add up to an overall
  judgement in VistaDex.

**Takeaway:** tools like this should be judged by whether people's judgement follows the evidence, not by how far
they move confidence.

---

## 3. Problem, stakeholders and requirements

### The problem
- People use general chatbots (ChatGPT, Claude, Gemini, Copilot) to assess ideas. The answers can be sycophantic
  [Sharma 2024], cite sources that do not support them [Liu 2023], and convince people even when wrong [Si 2024].
- Judging an early idea has no immediate right answer, so the person cannot check the chatbot's verdict.
- The team's own origin story: while researching ideas with AI help, confident "this is novel and unclaimed" claims
  were believed several times and turned out wrong on direct checking (docs/01-executive-summary.md).

### Stakeholders
- **Primary users:** founders and students screening their own ideas.
- **Institutional users:** accelerators, incubators, university programmes and investors who need a quick,
  checkable first pass over many applications.
- **Affected parties:** the people described in an idea, and the real startups named as shut down (reputational
  harm).
- TODO(team): add what the stakeholder conversations found (who, when, n) — e.g. the PIEDS interview.

### Requirements (derived from the stakeholders' situation and the appropriate-reliance literature)
| | Requirement | How VistaDex meets it |
|---|---|---|
| **R1** | Split the idea into claims and check each one | Typed claim extraction; one status per claim |
| **R2** | Show the evidence for every status one tap away | Quotes collapsed under each claim ("Show sources") |
| **R3** | Treat uncertainty as a normal outcome, not an error | "Unverified" has equal visual weight; two-source rule |
| **R4** | Argue against the idea as visibly as for it | Objections in the same card, type size and spacing as claims |
| **R5** | Give no verdict, and make every number explainable | No good/bad wording; score computed in code with "How this was calculated" |

---

## 4. The product

### What a person does
Fill in a structured description (title, pitch, problem, solution, optional moat, industry, role, target markets) →
press Run → a five-stage progress window (about a minute; median 73 s) → one long report.

### The pipeline (five steps)
1. **Claims:** extracts typed, checkable claims (novelty, market size, defensibility, traction). Rules type them;
   an LLM only for claims the rules cannot type.
2. **Evidence and status:** searches the web for each claim and has an LLM label each source's stance with a
   verbatim quote; the **status is computed in code** from independent domains:
   - **confirmed** = ≥ 2 independent sites support and none contradict
   - **contradicted** = ≥ 2 contradict and none support
   - **disputed** = sources on both sides
   - **unverified** = anything else (no evidence, one source, provider failure)
   Confidence is the count of independent sources, never the model's self-assessment.
3. **Competitors and Big Tech activity:** named on fetched pages with quotes, under the same two-source rule
   (fewer than 2 sources → "unverified"; searched and nothing found → "none found").
4. **Graveyard:** matches the idea against **1,045 shut-down startups, each confirmed by two sources**, shown as
   *leads to check* with the cause of death, the shared words and a plain match strength.
5. **Objections:** a stronger model that may only argue against the idea; any approval is filtered out in code.

Hosted LLMs (Groq- and Mistral-hosted) extract claims and judge quotes; a Cloudflare Worker proxy holds the keys;
everything else, including the score, is deterministic code.

### The report (sections, with a sticky jump nav)
Summary (VistaDex Score + "How this was calculated", overlap band, four status tiles) · Profile (radar + donut) ·
Claims & evidence · Leads to check (competitors + graveyard) · Objections · Big Tech risk · Legal · Market.
A "Before you rely on this" note precedes the score so the caveat is read before the number anchors judgement.
"This looks wrong" lets a reader flag an item.

### The VistaDex Score (explainable by construction)
A weighted mean of the axes that have enough data, computed in `prototype/core/scoring.js`; every weight and
threshold lives in `prototype/core/scoring-config.js` and is pinned by a test.

| Axis | Weight | Rule (summary) |
|---|---|---|
| Novelty | 25 | Starts at 100; −12 per competitor (max 5); −30 per contradicted novelty claim; **capped at 70 when no competitors were found** |
| Market | 20 | TAM on a log scale ($10M → 0, ≥ $1B → 100), only from a figure quoted by ≥ 2 sources |
| Defensibility | 20 | Base 50; a stated moat is at most +10; claims and moat objections move it |
| Graveyard distance | 15 | Distance to the closest shut-down startup; capped at 70 when nothing matched |
| Evidence | 10 | Share of claims whose status rests on ≥ 2 independent sources (100 × backed / all claims) |
| Legal (regulatory load) | 10 | −15 per rule named by ≥ 2 sources for the target markets; capped at 70 when none found |
| Big Tech risk | 10 | Shown, but **not counted** until the team defines what "low risk" needs as evidence |

Rules that make it honest: an axis without enough data shows "Not enough data" and is left out (never drawn as
zero); a score needs ≥ 3 axes and ≥ 50% of the weight; **absence never scores as a good result**; no grades,
no confidence percentages, scores in ink (never coloured good/bad).

### Visual design (the three interface rules)
- **Two-source labels:** "unverified" is a normal outcome with equal visual weight; **no status hue is green**
  (confirmed is blue, contradicted dark red, disputed amber, unverified plum), so "confirmed" never reads as
  "good". Every status is a word plus an icon, never colour alone; hues verified distinguishable under
  protanopia, deuteranopia and tritanopia.
- **Absence never scores as good** (caps above).
- **The score is computed in code**, never by a model.
- Design language: deep-green page, cream reading panels, lime primary action, charcoal "product windows";
  Fraunces / Instrument Sans / JetBrains Mono; WCAG 2.2 AA; works at 320–360 px.

### Two editions, one build
| | Public demo (default) | Pitch / internal (`#edition=pitch`) |
|---|---|---|
| Who | Anyone from the LinkedIn link | The team, in pitches |
| Telemetry | Yes, after the Welcome notice | None |
| Walkthrough, feedback | Yes | No |
The pitch edition is a client-side switch and **not protected** — never describe it as locked.

### Stack
Vite + React + TypeScript + Tailwind + shadcn/ui (static site on Cloudflare/GitHub Pages) · framework-free pipeline
in `prototype/core/` shared by browser and Worker · Cloudflare Worker + D1 for `/screen`, `/events`, `/export`,
the Research Console and retention · node:test + Chrome-driven parity and a11y checks. Runs end to end with zero
API keys in a labelled in-browser demo mode.

---

## 5. Design decisions and trade-offs

(Table 1 of the final report.)

| Decision | Why | Cost | Alternative considered |
|---|---|---|---|
| A status needs two independent sites that agree, and none against | R1, R3; a single citation may not support the claim [Liu 2023] | Many claims stay "unverified" | One source, or the model's own judgement |
| No overall verdict | R5; a verdict invites over-reliance [Passi 2022] and sycophancy [Sharma 2024] | Less satisfying for someone who wants an answer | Go / no-go verdict, as chatbots give |
| Score computed in code, with "How this was calculated" | R5; a number must be checkable | Less nuanced than a model's overall judgement | A model-assigned score or grade |
| Status as word and icon; no status hue is green | R3; "confirmed" must not read as "good"; colour-vision accessibility | Slower to scan than traffic lights | Red / amber / green |
| Objections in the same card, type and spacing as claims | R4; counter one-sided answers [Sharma 2024] | A longer report | A collapsed "risks" section |
| Shut-down startups shown as "leads to check", with cause and shared words | A shared word is not a shared fate; naming real startups risks harm | Weaker warning signal | "Similar startup failed" warnings |
| Sources collapsed under each claim, one tap away | R2; verification must be cheap [Vasconcelos 2023] | Most people never expand them | All quotes inline, or links out only |
| "Before you rely on this" note above the score | The caveat must be read before the number anchors | One more thing to read | Caveat after the score or in a footnote |

The common cost is **persuasiveness**: a report with many unverified claims can look less helpful than a fluent
chatbot answer. We kept a score so batches of ideas can be compared, but made it decomposable.

---

## 6. Related work, and how it shaped the design

- **Appropriate reliance and automation bias.** Trust should match reliability [Lee & See 2004]; over-reliance and
  disuse are both failures [Parasuraman & Riley 1997]; appropriate reliance, not trust, is the goal [Schemmer 2023;
  Passi & Vorvoreanu 2022].
- **Explanations and cognitive forcing.** Explanations rarely give complementary human–AI performance [Bansal 2021;
  Fok & Weld 2024]; cognitive forcing [Buçinca 2021] and cheaper verification [Vasconcelos 2023] reduce
  over-reliance.
- **LLM uncertainty and verification.** Expressed uncertainty lowers over-reliance [Kim 2024]; people follow
  LLM-search errors [Spatharioti 2023]; AI help harms tasks outside its competence [Dell'Acqua 2023]; chatbots are
  sycophantic [Sharma 2024], cite unsupported sources [Liu 2023] and persuade even when wrong [Si 2024].
- **Gap:** this work mostly uses tasks with known answers and a single system. We study an open judgement (an early
  idea) against the chatbot each person already uses.

From the literature to the requirements: reliance should follow evidence, not fluency → the claim is the unit, with
its sources (R1, R2); verification helps only when cheap → quotes one tap away (R2); expressed uncertainty lowers
over-reliance while sycophancy pushes towards what the user hopes → "unverified" is first-class and objections
are as visible as support (R3, R4); a verdict invites over-reliance → none, and the only number is decomposable (R5).

---

## 7. The study

### Research questions
- **RQ1** Does judgement follow the evidence or the authority of the answer?
- **RQ2** Do people open the evidence, and do their reports match their behaviour?
- **RQ3** How do they perceive the two tools?

Pre-registered hypotheses (docs/STUDY-PROTOCOL.md): H1 confidence change differs between tools (primary); H2
evidence opening; H3 agreement differs by claim status; H4 opening evidence is associated with confidence change;
H5 preferences and answer content.

### Design and procedure (Fig 2)
- **Within subjects, counterbalanced** by participant code: Order A (chatbot first) n = 11, Order B (VistaDex
  first) n = 9.
- Each participant judged **one idea**: one of four fixed, hand-written ideas (13 pairs) or their own (7 pairs).
- **Chatbot part:** their own chatbot (ChatGPT 6, Claude 6, Gemini 6, Copilot 1, other 1; 15 said it searched the
  web) with **one fixed prompt** asking for what VistaDex provides (claims, evidence, competitors, failed startups,
  risks); they read the answer and pasted it back.
- **VistaDex part:** ran the idea live and read the report freely.
- **Measures, each part:** confidence in the idea before and after (0–100), trust, usefulness, "helped me see
  what to verify", effort (1–7), self-reported sources checked; VistaDex also logged evidence opened and an agree /
  not sure / disagree vote on each claim and objection. **Then:** six forced-choice comparisons, the meaning of
  "unverified", prior trust in and use of AI chatbots (1–7).

### Participants
30 enrolled, **20 completed both parts**: 12 students, 5 founders, 2 investors, 1 without a role. 23 November –
1 December 2026 (study versions 17–24). Participants accepted an on-screen notice; no names or idea text in the
telemetry; data kept 12 months under a random identifier with the right to withdraw; the pasted chatbot answer and
a report snapshot were stored for the comparison, as the study page said. TODO(team): ethics approval / exemption.

### Analysis
Pre-specified: exact two-sided Wilcoxon signed-rank on confidence change, VistaDex minus chatbot (primary); the same
for 7 secondary measures (Holm); an order check; evidence opened; votes by status; sign tests for the six
preferences (Holm). Effect sizes: matched-pairs rank-biserial r or Cliff's δ, bootstrap 95% CIs (10,000 resamples).
Sensitivity: only pairs that moved the slider; confidence after; mixed model `confidence ~ tool × time + order +
(1 | participant)`. Everything else is labelled **exploratory**.

Data volume: 4,387 events, 61 sessions (4 TEST sessions excluded), 35 comparison rows, 68 pipeline traces;
43 runs started, 36 completed (all live), 4 failed (3 timeouts at 240 s).

---

## 8. Results

### 8.1 RQ1 — judgement and evidence

**Headline: the chatbot lowered confidence, most for people who already trusted AI; VistaDex did not on average.**

| | AI chatbot | VistaDex |
|---|---|---|
| Mean confidence before → after (0–100) | 56 → 41 | 56 → 56 |
| Went down / unchanged / up | 15 / 2 / 3 | 8 / 4 / 8 |
| Change against zero (exact Wilcoxon) | p = .001 | p = .75 |

**Primary test (H1):** VistaDex − chatbot change, median **+18** points, W+ = 115, W− = 21 (16 non-zero pairs),
exact **p = .012**, **r = 0.69 [0.20, 1.00]**.

Sensitivity (all pre-specified, all reported):

| Analysis | n | Estimate | p | Effect [95% CI] |
|---|---|---|---|---|
| Primary: change, VistaDex − chatbot | 20 | median +18 | .012 | r = 0.69 [0.20, 1.00] |
| (a) Only pairs that moved the VistaDex "before" slider | 10 | median +5 | **.31** | r = 0.50 [−0.33, 1.00] |
| (b) Confidence after instead of change | 20 | median +12 | .010 | r = 0.69 [0.28, 0.96] |
| (c) Mixed model, tool × time | 20 × 4 | b = 15.5 points | .017 | [2.8, 28.2] |
| Order check | 11 + 9 | | .44 | |
| First part only (between subjects) | 11 + 9 | −17 vs −6 | .24 | δ = 0.32 |

**How to say it:** suggestive, not established. (b) and (c) agree; (a) points the same way but is not significant,
and 10 of 20 VistaDex "before" sliders stayed at the default of 50. Carry-over: the second "before" equalled the
first "after" in only 8 of 20 pairs.

**Prior trust in AI (exploratory):** chatbot change vs prior trust ρ = **−0.76** [−0.86, −0.57], p < .001.
High-trust participants (≥ 5 of 7, n = 10) changed by **−29**, the rest by **−2**. For VistaDex, weaker:
ρ = −0.45 [−0.78, 0.01] (−5 vs +4). Prior AI *use* points the same way for the chatbot (ρ = −0.44, p = .055).

**Labels were read, not taken on trust (H3):**

| Claim status | Agree | Disagree | Votes |
|---|---|---|---|
| Confirmed | 78% | 9% | 58 |
| Disputed | 58% | 25% | 12 |
| Contradicted | 54% | 46% | 13 |
| Unverified | 49% | 30% | 53 |

136 latest votes in 27 runs. Within a run, more agreement with confirmed than unverified claims in **11 of 16
runs** (1 the other way, 4 ties; sign test **p = .006**); permutation test on the status × vote table χ² = 16.7,
**p = .011**. Only 6 of 27 runs agreed with every claim. 19 of 26 (73%) read "unverified" correctly as "not enough
independent sources either way". Objections drew 50% agreement regardless of severity (high 46%, low 50%);
7 "This looks wrong" flags.

### 8.2 RQ2 — evidence use

**About half opened the evidence, and they became more cautious; self-reports missed this.**

| Of 36 completed VistaDex runs | Runs |
|---|---|
| Expanded sources inside the report ("Show sources", 39 presses) | 13 (36%) |
| Opened a source page | 3 |
| Opened "How this was calculated" | 7 |
| Any inspection | 16 (44%) |

- Yet **19 of 22** said they checked no sources after VistaDex (24 of 24 after the chatbot).
- **Exploratory:** the 9 who opened the evidence *lowered* their confidence (mean −8) and trusted it a little less
  (5.1 vs 5.5); the 11 who did not *raised* it (+6). p = .085, Cliff's δ = −0.46 [−0.85, 0.01]. The same split
  shows no difference for the chatbot (−13 vs −18, p = .65), so it is not just "careful people". Association
  only: people chose whether to open.

### 8.3 RQ3 — perception

**VistaDex was seen as more honest about uncertainty and more accurate, at the cost of time.**

Six forced choices (n = 20; exact sign tests over those who chose a tool, Holm across six):

| Which one… | VistaDex | Chatbot | Same | p | Holm p |
|---|---|---|---|---|---|
| was more honest about what it did not know | **18** | 2 | 0 | < .001 | **.002** |
| was more accurate | **15** | 3 | 2 | .008 | **.038** |
| showed the risks better | 12 | 6 | 2 | .24 | .63 |
| helped more overall | 11 | 5 | 4 | .21 | .63 |
| is better for deciding | 11 | 4 | 5 | .12 | .47 |
| gave better evidence | 9 | 4 | 7 | .27 | .63 |

The option shown first was not favoured (51 of 100 non-"same" choices, p = .92).

Secondary measures (Holm across 7; none survives correction):

| Measure | Chatbot median [IQR] | VistaDex median [IQR] | p | Holm p | r [95% CI] |
|---|---|---|---|---|---|
| Confidence after (0–100) | 45 [27.5, 52.5] | 50 [48.8, 70] | .010 | .068 | 0.69 [0.28, 0.96] |
| Trust in the assessment (1–7) | 5 [4, 5] | 5.5 [5, 6] | .018 | .11 | 0.77 [0.34, 1.00] |
| Useful for judging (1–7) | 5 [4, 6] | 5 [4, 6] | .56 | .85 | 0.22 [−0.40, 0.77] |
| Helped see what to verify (1–7) | 5 [4, 5.2] | 5.5 [4.8, 6] | .13 | .54 | 0.55 [−0.09, 1.00] |
| Effort (1–7) | 5 [4, 6] | 4 [3, 5.2] | .37 | .85 | −0.32 [−0.85, 0.40] |
| Sources checked, self-report (0–2) | 1 [0, 1.2] | 0 [0, 1] | .28 | .85 | −0.44 [−1.00, 0.25] |
| Time on the part (min) | 4.3 [2.7, 7.3] | 7.2 [4.9, 9.1] | .019 | .11 | 0.59 [0.15, 0.91] |

Means: trust 4.7 vs 5.3; effort 4.8 vs 4.3. The VistaDex part includes about a minute waiting for the run.

**Open answers (first pass, one coder; to be verified by two):**

| Theme | n | Example |
|---|---|---|
| *After the chatbot ("why")* — a verdict on the idea | 4 | "the idea is a flop", "a pretty tarpit idea", "not worth investing" |
| Next steps to take | 1 | "interact more with people from the industry" |
| *After VistaDex* — what to look into | 3 | competitors, legal problems, cons |
| The report was hard to read | 1 | "very confusing" |
| *Why one tool was preferred* — structure and visual clarity | 3 | "the UI itself separated the different aspects" |
| Labels show what to research | 1 | "a clearer picture on which aspects … I should research" |
| Wants more depth | 1 | |
| Familiarity with the chatbot | 1 | "existing legacy of the AI chatbot" |

The contrast in one line: **after the chatbot people wrote verdicts; after VistaDex, what to look into.**

### 8.4 Exploratory: the counter-finding and the chatbot answers
- **Chatbot scepticism was partly warranted:** its drops were larger when the VistaDex report held more
  contradicted claims (ρ = **−0.55** [−0.83, −0.15], p = .018, n = 18). Changes after VistaDex did *not* track that
  count (ρ = +0.28 [−0.23, 0.72]): claim-level evidence did not add up to an overall judgement.
- **Chatbot answers:** median 1,528 words, 14 links surviving the paste (VistaDex reports: median 22 sources),
  5.9 hedges per 1,000 words; 5 answers contained an explicit verdict phrase. None of length (ρ = −0.12), links
  (−0.06), verdict phrases (0.29) or hedges (0.36) predicted the chatbot's effect (all p ≥ .12); prior trust in AI
  did.

### 8.5 System performance
- 43 runs started, 36 completed, median **73 s** (IQR 47–91), 4 failed (3 timeouts at 240 s).
- 182 claims: 42% confirmed, 38% unverified, 12% contradicted, 8% disputed; median 5 claims per run.
- Waiting-screen graveyard quiz: started in 14 of 43 live runs, 50% of answers correct.

---

## 9. Discussion: what it means

**What "better" means here.** VistaDex does not aim to move confidence, so an unchanged average is not a failure;
the question is whether confidence follows evidence. The chatbot's effect scaled with prior trust in AI — a
signature of automation bias [Parasuraman & Riley 1997]. After VistaDex, the direction depended on whether people
opened the evidence. But the chatbot's scepticism was partly warranted (contradicted claims, ρ = −0.55), and
claim-level evidence did not add up to an overall judgement. Without an answer key we **cannot claim better
calibration**.

**Design implications.**
1. Show the deciding quote in the claim card itself — opening sources went with more caution.
2. Ask people to open one source before rating a contradicted claim — a light cognitive-forcing function
   [Buçinca 2021].
3. Add a synthesis line on what the contradicted claims mean for the idea, without a verdict.

**One-sentence conclusion.** A chatbot moved confidence most for people who trusted AI; an evidence-linked report
moved it as far as people opened the evidence. Such tools should be judged by whether judgement follows the
evidence.

---

## 10. Feasibility, ethics and society

**Feasibility and extensibility.** Static site plus a small serverless proxy; runs end to end without keys in a
labelled demo mode; every weight and threshold in one config file pinned by tests. Live runs: median 73 s; 4 of 43
failed. New claim types, markets or OpenAI-compatible model backends plug in without changing the interface; the
graveyard grows as entries are confirmed by two sources (1,045 on 6 Dec). The binding constraint is cost: free-tier
model and search quotas cap runs per day (the proxy enforces a daily cap and per-IP rate limits).

**Daily use.** A founder screens an idea in about a minute and gets a list of what to check; an accelerator can
screen a batch and compare decomposable scores, with the reasons one tap away.

**Ethics and society.**
- Recording starts only after a Welcome notice; "Use without recording" records nothing; telemetry describes runs by
  lengths and counts, never idea text; 12-month retention; delete-my-session.
- **Gatekeeping risk:** institutions could reject applications on the score. Mitigation: no verdict, decomposable
  score — a mitigation, not a guarantee.
- **Reputational harm:** naming real startups as failures can hurt founders → matches are framed as leads with the
  cause and the evidence.
- **Uneven web coverage:** ideas aimed at under-covered markets see more "unverified"; the report says "nothing
  found in N sources" rather than treating absence as evidence.

---

## 11. Limitations and next steps

Limitations: a small, self-selected sample, mostly students and founders; sliders often left at default (10 of 20);
own ideas in 7 pairs; a chatbot prompt that mirrored VistaDex's sections; no answer key; one session; the report
changed slightly across study versions 17–24. The inspection and AI-trust analyses are exploratory and
correlational.

Next:
1. Start the "before" slider unset, or require a touch (sensitivity (a) depends on it).
2. Count in-report source expansion as "evidence opened" in the Research Console.
3. Fill the answer key (`DEFAULT_ANSWER_KEY` in `worker/src/research-join.js`) to measure appropriate reliance per
   claim [Schemmer 2023].
4. Add the synthesis line and the source-before-rating forcing function.
5. Recruit beyond 20 pairs, balanced across ideas, with more investors and accelerator staff; pilot with an
   accelerator.

---

## 12. Slide-ready material

### Numbers cheat sheet (say exactly these)
| Say | Number |
|---|---|
| Participants | **20 complete pairs of 30 enrolled** (12 students, 5 founders, 2 investors, 1 other) |
| Dates | 23 November – 1 December 2026 |
| Chatbot confidence | 56 → 41 (down for 15 of 20; p = .001) |
| VistaDex confidence | 56 → 56 (8 down, 4 same, 8 up; p = .75) |
| Primary effect | median +18 points, p = .012, r = 0.69 [0.20, 1.00] |
| Caveat | moved-slider pairs only (n = 10): p = .31 |
| Trust in AI × chatbot effect | ρ = −0.76; high-trust −29 vs rest −2 |
| Evidence openers | −8 vs +6 (p = .085, δ = −0.46) |
| Opened evidence | 44% of runs; but 19 of 22 said "0 sources" |
| Agreement by status | confirmed 78%, unverified 49%; 11 of 16 runs, p = .006 |
| Honest about uncertainty | 18 of 20 (Holm p = .002) |
| More accurate | 15 vs 3 (Holm p = .038) |
| Time | 7.2 vs 4.3 min |
| Graveyard | 1,045 shut-down startups, each confirmed by two sources |
| Run time | median 73 s |

Words to avoid on slides: "VistaDex is better / more accurate" (say "was *chosen* as more accurate"), "improves
calibration", "reduces automation bias", "good idea / bad idea", "about 20 people", "proves".

### Suggested 15-minute deck (≈ 14 slides, + video and live demo)
The presentation must include a video and a demo of the design (course announcement). Fonts and colours: reuse the
product's tokens (deep green `#0B3B2C`, lime `#CBEF6A`, cream `#EEF2E2`; chatbot series orange `#E69F00` circles,
VistaDex series deep green squares — the same encoding as the paper figures).

| # | Slide | Content | Visual | Time |
|---|---|---|---|---|
| 1 | Title | Title, team, course | Product screenshot (Fig 1) | 0:20 |
| 2 | Teaser video | 30 s teaser | video | 0:30 |
| 3 | The problem | People ask chatbots about ideas; fluent ≠ founded; no ground truth | 3 citations (sycophancy, unsupported citations, persuasion) | 1:00 |
| 4 | Stakeholders & requirements | Founders/students, accelerators/investors, affected startups; R1–R5 | Table of R1–R5 | 1:00 |
| 5 | Our approach | Claims + evidence instead of an answer; no verdict | Before/after: chatbot answer vs claim cards | 0:45 |
| 6 | How it works | Five steps; two-source status rule | Pipeline diagram (§4) | 1:00 |
| 7 | Design decisions | 3 rules + 3–4 rows of the rationale table (decision · why · cost · alternative) | Table (§5) | 1:15 |
| 8 | Live demo | Run a sample idea (pitch edition, or "Use without recording"); open sources; "How this was calculated" | live / demo video | 2:30 |
| 9 | Study design | RQ1–3; within subjects, counterbalanced, own chatbot, fixed prompt; measures | Fig 2 | 1:00 |
| 10 | RQ1 result | Chatbot 56→41, VistaDex 56→56; +18, p = .012; caveat p = .31; trust ρ = −0.76 | Fig 3a, 3b | 1:30 |
| 11 | RQ2 result | 44% opened evidence, self-report missed it; openers −8 vs +6 | Fig 3c + small table | 1:00 |
| 12 | Labels & RQ3 | 78% vs 49%; 18/20 honest, 15 vs 3 accurate; verdicts vs "what to look into" | Fig 4 | 1:15 |
| 13 | What it means | "Better" = judgement follows evidence; counter-finding ρ = −0.55; 3 design implications | 3 icons | 1:00 |
| 14 | Feasibility, ethics, limits, next | Static site + proxy, 73 s, quotas; gatekeeping/reputation/coverage; small sample, slider default, no answer key | Two columns | 1:00 |
| — | Q&A (3–5 min) | Backup slides: sensitivity table, secondary measures table, score weights | | |

Likely questions and short answers:
- *"So is VistaDex more accurate?"* — We can't say; there is no answer key. Participants *chose* it as more accurate
  (15 vs 3) and as more honest about uncertainty (18 of 20).
- *"Isn't no change in confidence a failure?"* — No: it isn't meant to push confidence either way. What matters is
  whether confidence followed the evidence; it moved down for those who opened it and up for those who did not.
- *"Why is the main result only suggestive?"* — Half the VistaDex "before" sliders stayed at the default; among the
  10 who moved it, p = .31. Two other analyses agree with the main result.
- *"Couldn't the chatbot just be right to be sceptical?"* — Partly yes: its drops tracked contradicted claims
  (ρ = −0.55). That is why we propose a synthesis line.
- *"Why not let the model score the idea?"* — A model's score can't be checked; ours is a formula with every input
  shown.

---

## 13. Title options

Current: *Evidence Before Judgement: How People Use an Evidence-Linked Idea Screener Compared with AI Chatbots.*

Shortlist discussed (team to choose): **"Receipts, Please: Claim-Level Evidence for Judging Startup Ideas"** ·
**"Don't Trust Me, Check Me: An Idea Screener That Refuses to Give a Verdict"** · **"Vibes vs. Verified: How
People Judge Startup Ideas with Chatbots and Evidence"** · "'Great Idea!' Says Who? Evidence-Linked Screening vs.
AI Chatbots for Startup Ideas" · "Show, Don't Judge: Designing AI That Lets People Decide".

---

## 14. Where everything lives, and how to reproduce it

| What | Where |
|---|---|
| Paper source (one file, two builds) | `paper/main.tex`; `paper/build.sh [submission\|preview\|both]` |
| Every number in the paper | `paper/generated/numbers.tex` / `.json` (from `paper/scripts/stats.py`) |
| Long-form reading of the data | `paper/INSIGHTS.md` |
| Paper notes, track rules, rubric mapping | `paper/README.md` |
| Handoff for the next session | `paper/HANDOFF.md` |
| Study protocol and pre-specified analysis | `docs/STUDY-PROTOCOL.md`, `docs/STUDY-NOTES.md` |
| Product docs | `README.md` (repo root), `docs/01–10`, `docs/GUIDE.md`, `docs/BACKEND-HANDOFF.md`, `docs/DEPLOY.md` |
| App / pipeline / proxy | `web/`, `prototype/core/`, `worker/` |
| Videos (other session) | branch `claude/great-feynman-t8ibgw`, `paper/video/` |

Reproduce the paper from a fresh export (participant data stays **outside** the repo):
```bash
paper/scripts/run_all.sh <data dir>
```
`<data dir>/data/` must hold `events.json`, `comparisons.json`, `traces.json` (Research Console export),
`snapshot.txt` and `graveyard_stats.json`; Fig 1 comes from `node paper/scripts/capture_fig1.cjs <data dir>/shots`.
The script runs the analysis, writes the numbers and tables, draws the figures at both widths and builds both PDFs
(about a minute). Details in `paper/HANDOFF.md`.

---

## 15. Open items for the team

Shown in red as `[TODO(team): …]` in the PDFs:
1. Stakeholder findings (who, when, n) in the Introduction.
2. Ethics approval or exemption (Study → Participants).
3. Two coders for the open answers (Appendix D is one coder's first pass).
4. Acknowledgements (advisor) and confirming the generative-AI disclosure draft (Claude for code, analysis scripts
   and text drafts; Gemini text-to-speech voice in the videos).
5. Check every reference against its DOI/arXiv page and each claim made about it.
6. Choose the final title.
7. For CHI: add ORCIDs; the A0 poster and "key discussion points" are still to make.

---

## 16. References

- Bansal et al. 2021. Does the Whole Exceed its Parts? The Effect of AI Explanations on Complementary Team
  Performance. CHI.
- Buçinca, Malaya, Gajos 2021. To Trust or to Think: Cognitive Forcing Functions Can Reduce Overreliance on AI in
  AI-Assisted Decision-Making. PACM HCI (CSCW).
- Dell'Acqua et al. 2023. Navigating the Jagged Technological Frontier. HBS Working Paper 24-013.
- Fok & Weld 2024. In Search of Verifiability: Explanations Rarely Enable Complementary Performance in AI-Advised
  Decision Making. AI Magazine.
- Holm 1979. A Simple Sequentially Rejective Multiple Test Procedure. Scandinavian Journal of Statistics.
- Kim et al. 2024. "I'm Not Sure, But…": Examining the Impact of Large Language Models' Uncertainty Expression on
  User Reliance and Trust. FAccT.
- Lee & See 2004. Trust in Automation: Designing for Appropriate Reliance. Human Factors.
- Liu, Zhang, Liang 2023. Evaluating Verifiability in Generative Search Engines. Findings of EMNLP.
- Parasuraman & Riley 1997. Humans and Automation: Use, Misuse, Disuse, Abuse. Human Factors.
- Passi & Vorvoreanu 2022. Overreliance on AI: Literature Review. Microsoft.
- Schemmer et al. 2023. Appropriate Reliance on AI Advice: Conceptualization and the Effect of Explanations. IUI.
- Sharma et al. 2024. Towards Understanding Sycophancy in Language Models. ICLR.
- Si et al. 2024. Large Language Models Help Humans Verify Truthfulness — Except When They Are Convincingly Wrong.
  NAACL.
- Spatharioti et al. 2023. Comparing Traditional and LLM-based Search for Consumer Choice. arXiv.
- Vasconcelos et al. 2023. Explanations Can Reduce Overreliance on AI Systems During Decision-Making. PACM HCI
  (CSCW).

(Full entries in `paper/refs.bib`; still to be checked against their DOI pages — open item 5.)
