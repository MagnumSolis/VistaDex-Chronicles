# VistaDex blog post: writing plan (due Tue 1 Dec 2026)

Written 30 Nov 2026. This is the plan as it stood after the IC confirmed that humanizer output is allowed. See `README.md` for what happened when it was tried (Pangram still flagged it).

## Ground rules

Prof. Mehrotra confirmed in person: raw chatbot text never goes into the blog, but humanizer output may. So every AI-drafted section goes chatbot, then humanizer, then the owner's edit, then Pangram, before it lands in the blog.

**Humanizer output is a draft to edit, not finished text.** Pangram says it "can detect AI-generated text even after it has been 'humanized'" ([pangram.com](https://www.pangram.com/)), and it flags AI-edited passages separately.

**Humanizers bend facts.** They swap technical terms for synonyms and sometimes change numbers or meaning. Every humanized section gets checked against the protected-terms list below.

| Fine | Not fine |
| --- | --- |
| Chatbot drafts, as input to the humanizer | Raw chatbot text pasted into the blog |
| Humanizer output, edited by the section owner | Wording from the reader review pasted in as is |
| Charts and diagrams | AI "improve" buttons (Grammarly, QuillBot, Docs "Help me write") after your edit |
| Reader feedback with the course prompt (Prompt.txt) | A humanizer run over the stitched draft |
| Spell-check | |

## The ART·E pattern

ART·E ([OpenPipe, Apr 2025](https://openpipe.ai/blog/art-e-mail-agent), about 2,840 words) leads with its result, explains a simple system, and spends real space on what went wrong. Copy that order, not its words.

| ART·E move | Why it works for a reader | VistaDex version |
| --- | --- | --- |
| Result first: two bold numbers and two charts | The payoff is clear in ten seconds | Our clearest study numbers, then a chart |
| Why this problem matters | Gives the stakes before the method | People act on confident AI answers about startup ideas |
| Realistic data built on purpose, with an example table | Shows care, not luck | The graveyard and one study idea shown as participants saw it |
| A deliberately simple system (3 tools, 10-step limit) | The reader can picture it | Claims, evidence, graveyard match, the Objector |
| Prompted baselines tested first | Makes the comparison fair | Each participant's own chatbot |
| What went wrong (a reward the model gamed by repeating its last tool call) | The most memorable part | Idea C timing out, own-product claims "confirmed", the test code that faked a p-value |
| Costs (one H100, about $80) | Answers "could I do this?" | Free-tier stack (add the real monthly cost if known) |
| Tips for readers | Something to keep | "Lessons you can use" |

## Outline and owners

| # | Section | Owner | Words | Rubric line it serves |
| --- | --- | --- | --- | --- |
| 1 | Opening and headline result | Lakshit | 150 | Readability for a non-expert |
| 2 | Asking a chatbot whether an idea is new | Aditya | 250 | Stakeholder alignment |
| 3 | What we built | Kushagra | 400 | Technical quality |
| 4 | What we threw away, and what broke | Aditya | 350 | Design-decision reflection |
| 5 | How we tested it | Lakshit | 350 | Validation of the UX, test method |
| 6 | What we found | Lakshit | 600 | Validation of the UX |
| 7 | What this doesn't show + Lessons | Richeek | 300 | Validity problems, discussion |
| 8 | What we'd do next, links, credits | Richeek | 150 | Feasibility, extensibility |

## Figures

1. The pipeline (idea, claims, evidence, graveyard, Objector, report)
2. The study flow (register, two parts in alternating order, compare)
3. Confidence change per person, chatbot vs VistaDex (`data/confidence-change-pairs.csv`)
4. The six head-to-head questions (`data/comparison-preferences.csv`)
5. Still missing: a screenshot of a real report (use the pitch edition, `#edition=pitch`, which records nothing)

Write every caption by hand. Give every figure alt text.

## Writing method (as planned)

1. **Add your notes.** What broke, what surprised you, a number from the console, something a participant said.
2. **Draft with a chatbot** using the drafting prompt below, one section per chat.
3. **Humanize** with the same tool and settings for every section.
4. **Edit by hand.** Check every protected term, put back dropped facts, add two specifics of your own.
5. **Pangram the section.** Rewrite flagged sentences by hand rather than humanizing again.

**Protected terms:** VistaDex, the Objector, the graveyard, claim-level evidence, trust calibration, within-subjects, counterbalanced, Wilcoxon signed-rank, Likert, Project 14, GikaGraph, APPCAIR JAW 2026, Groq, Mistral, TinyFish, Cloudflare, D1, MongoDB Atlas, Ideas A, B, D and E, 1,017, 388 s, and every number from the study.

### Drafting prompt

```text
You are helping a student team draft one section of a blog post about their HCI course project, VistaDex.

Style: a technical blog post written by the engineering team that built the thing (OpenPipe's ART-E post is the model). First person plural ("we"). Paragraphs of 2-3 sentences. Plain words. Concrete numbers. Honest about what went wrong. No marketing language, no closing summary sentence, no headings inside the section.

Rules:
- Use ONLY the facts and notes below. Do not add facts, numbers, names, citations or quotes.
- Where a fact says [fill], keep [fill] in the text.
- Keep these terms exactly as written: VistaDex, the Objector, the graveyard, claim-level evidence, within-subjects, counterbalanced, Wilcoxon signed-rank.
- Length: about [WORDS] words.

Section: [SECTION NAME]
Its job in the post: [ONE LINE]

Facts:
[PASTE THE SECTION'S FACTS]

Our own notes:
[PASTE YOUR NOTES]
```

## Final checks

- [ ] **Reader review** with the course feedback prompt on the whole draft; make its fixes by hand.
- [ ] **Fact check** every number and protected term against `README.md` and the study docs.
- [ ] **Pangram** on the full stitched text; rewrite flagged sentences by hand.
- [ ] **Rubric pass:** stakeholder problem, why this approach, trade-offs, how it was tested and its validity problems, whether it would work day to day.
- [ ] **Submission** through the Google Form ([forms.gle/3JgCt6P2fQxEv3qEA](https://forms.gle/3JgCt6P2fQxEv3qEA)) by Tue 1 Dec EoD, with names, group ID, captions and working links.
