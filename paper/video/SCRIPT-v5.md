# Script v5 (draft for review)

Nothing is recorded or rendered until you approve this. Every number below was checked on 30 Nov 2026:

| Fact | Value | Source |
|---|---|---|
| Study participants | **30** | Research Console export (TEST codes excluded) |
| Compared both tools | **20** | same |
| Said VistaDex was "more honest about what it didn't know" | **18 of 20** (exactly 9 in 10) | forced choice in the study |
| Said VistaDex was more accurate | **15 of 20** (3 in 4) | same |
| Confidence change after the chatbot / after VistaDex | **−16 points** / **about 0** (p = 0.001 / 0.75) | paired, 20 people |
| Live reports run on the site | **67** | `/export?table=traces` |
| Dead startups in the graveyard | **1,017**, each confirmed by 2 independent sources | `/graveyard/stats` |
| Graveyard growth | automatic search **every 2 hours**; added only with 2 sources | `.github/workflows/graveyard-sync.yml` |
| Origin story | "six AI-proposed 'novel' ideas, every one already had funded competitors" | the Home page (`web/src/screens/Home.tsx`) |

## What founders say they want (research, 30 Nov)

1. **AI says every idea is great.** Founder threads and launch posts complain that chatbots over-affirm ideas
   (one test: ChatGPT said to build all three ideas it was given). Our Home page names this too: *sycophancy*.
2. **"I built it for months, then found out it already existed."** A recurring Indie Hackers / Reddit story.
3. **Validator scores you can't trust.** One user reported a tool giving 80/100 to a cliché prompt.
4. **Nobody checks whether the idea already failed.** The validators found search for demand on Reddit and the
   web; none search for dead startups. That's our graveyard.

So the pitch: **VistaDex is the honest second opinion.** It doesn't flatter you, it shows its proof, its score can be
taken apart, and it checks the graveyard as well as the competition. The use case: **serial founders** (and anyone
with more ideas than time) rule out the dead ends in minutes, before they spend months building.

---

## Hook options (pick one)

- **A (recommended, our true story):** "We asked an AI for six new startup ideas. It called every one of them
  novel. Every one already had funded competitors."
- B: "Ask a chatbot if your startup idea is good. It will almost always say yes."
- C: "The most expensive way to find out your idea already exists is to build it."

## Closing line options (pick one)

- **A (recommended):** "Before you spend a year on an idea, spend a minute on the evidence."
- B: "Don't ask if your idea is good. Ask what's true."
- C: "Less hype. More proof. You decide."

End card under the wordmark: the chosen line + `vistadex-app.pages.dev` + QR code.

---

## Demo (about 2:40, 15 blocks; changed blocks marked ✱)

**1 · Hook ✱** — We asked an AI for six new startup ideas. It called every one of them novel. Every one already had
funded competitors.

**2 · The problem ✱** — Chatbots are fast, and agreeable: they tend to tell you what you want to hear, without
showing what they checked. So we built VistaDex, the honest second opinion. It checks every claim against
independent sources, and shows you the proof.

**3 · Consent** — A short notice tells you what's recorded, and you can say no. Here, we skip recording.

**4 · The idea** — Describe the idea the way you'd pitch it. Our example is MinuteMate: an AI notetaker that joins
your video calls and writes the minutes.

**5 · Run** — Add your industry, role and market, and press Run. In under a minute, VistaDex pulls out the claims you
can check, looks each one up in independent sources, searches a graveyard of startups that shut down, and checks
Big Tech.

**6 · Summary** — The summary says how much was checked, four claims against nine sources, before it shows any number.

**7 · Score** — That number is computed in code, not by a language model. Open the breakdown: every part shows its
inputs, its weight, and what was searched. Market and defensibility lacked data, so they're left out, not guessed.

**8 · Claims** — Each claim gets one of four labels: confirmed, contradicted, disputed, or unverified. Always a word
and an icon, never just a colour. A label needs two independent sources, so this one stays unverified: only one backed it.

**9 · Sources** — Our first claim, "no tool transcribes video meetings automatically", is contradicted by three
sources. They're one tap away, so you can read each quote yourself.

**10 · The graveyard ✱** — Then the graveyard. Similar products and startups that shut down appear as leads to check,
with what killed them and the words you share. And the graveyard keeps growing: every two hours, VistaDex looks for
startups that have shut down, and adds one only when two independent sources confirm it. Over a thousand so far.

**11 · Objections** — Objections get the same space as the claims.

**12 · Big Tech and gaps** — Big Tech risk follows the same two-source rule. And where only one source names
something, like this consent law, it tells you to check it.

**13 · Who it's for ✱** — Every report stays in your browser, so you can compare ideas side by side. If you're a
serial founder with ten ideas and time for one, you can rule out the dead ends in minutes, and spend your months on
the one that holds up.

**14 · What we found ✱** — Thirty people took part in our study. Twenty compared VistaDex with the chatbot they
normally use. Eighteen of them said VistaDex was more honest about what it didn't know, and three in four found it
more accurate.

**15 · Close ✱** — VistaDex doesn't tell you your idea is great. It shows you what's true. Before you spend a year on
an idea, spend a minute on the evidence.

On screen for block 14: "30 study participants · 18 of 20 who compared both tools: more honest about what it didn't
know · 3 in 4: more accurate · 67 live reports". Block 10 adds the Home page's live counter ("1,017 shut-down
startups in the graveyard, each confirmed by two independent sources") with a highlight.

Dropped from v4: "people who opened the evidence became more cautious" (not re-checked on the new data) and
"more upfront about what it couldn't verify" (replaced by the study's exact question wording).

## Teaser (30 s, 4 lines)

**T1 ✱** — We asked an AI for six new startup ideas. Every one already existed.

**T2 ✱** — VistaDex checks every claim in your idea against independent sources, and a graveyard of over a thousand
dead startups.

**T3 ✱** — In our study, nine in ten people said it was more honest than their usual chatbot.

**T4 ✱** — Before you spend a year on an idea, spend a minute on the evidence.

---

## Visual fixes (from your screenshot)

- **Clear boundary.** The video background becomes **cream (#EEF2E2)**, so the deep-green site sits in a clearly
  framed window. The charcoal top bar with the URL stays; the window gets a 24 px radius. Captions become dark ink on cream.
  (Alternative if you prefer dark: a near-black charcoal background, #151815.)
- **Centred.** The window is centred horizontally and vertically, with equal margins, and the caption band sits
  below it. Its top edge no longer hugs the frame, so the top bar stops looking like it's floating.
- The hook, findings and end cards stay full-screen deep green (they're title moments, not the website), so the
  video alternates cream → green for chapters.
- Highlights, cursor, push-ins and transitions stay as they are (you liked them).
