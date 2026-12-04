# VistaDex: we showed people the evidence, and almost nobody looked

We built VistaDex, a tool that checks a startup idea claim by claim and puts the source behind every verdict one tap away. Then we asked 18 people to judge the same idea twice, once with the AI chatbot they normally use and once with VistaDex.

They trusted VistaDex more. 16 of 18 said it was more honest about what it didn't know, and they finished more confident in the idea than after the chatbot. But of the 20 people who used VistaDex, only 3 opened a single source. Most of them trusted the evidence without reading it.

- **16 of 18** said VistaDex was more honest than their chatbot about what it didn't know.
- **3 of 20** opened even one of the sources behind its verdicts.

This post covers why we built it, how it works, the things that broke along the way, and what that result means for anyone designing AI tools that "show their sources".

## Asking a chatbot whether an idea is new

This semester we ran the same experiment over and over without meaning to. Alongside the course project, Aditya was looking for a startup idea, and every few days an AI assistant would hand him one with real confidence: approval-fatigue monitoring for AI agents, chip-design AI, AI red-teaming as a service, a generic AI idea validator.

Each time, an hour of searching by hand turned up companies already doing it. Chip-design AI had ChipAgents, which has raised over $130M, and Synopsys. Red-teaming had HackerOne, Lakera and Confident AI. The idea validator had Preuve AI, IdeaProof and ValidatorAI, some of them around since 2022.

The answers were never obviously wrong. They read well and sounded sure, and they gave us nothing to check. That is the problem our course kept returning to: trust calibration, or whether the trust you put in an AI's answer matches what the answer deserves. Our brief, Project 14, asked for trust-calibration signals for AI assistants. We decided to build one for a decision people already hand to chatbots: is this startup idea new, and is it worth building?

## What we built

VistaDex takes a startup idea and returns a report you can check line by line instead of a paragraph you have to take on trust. You describe the idea in a short form: title, pitch, problem, solution, moat and target markets. About a minute later you get one long page: every claim the pitch makes, what the web says about each, startups that tried something similar and shut down, and the strongest arguments against the idea.

*Figure 1: the VistaDex pipeline. Models quote and argue; code sets every status and score.*

The rule we held to from the start: the language models read and argue, but they never decide. In stage 2 the model only labels whether a fetched page supports or contradicts a claim, and it has to back that with a quote that appears word for word on the page. Code then sets the status:

- **Confirmed:** at least two independent websites support the claim and none contradict it.
- **Contradicted:** at least two contradict it and none support it.
- **Disputed:** there are sources on both sides.
- **Unverified:** anything else, including no evidence, one source, or a provider that failed.

So "confidence" in VistaDex is a count of independent sources, never the model's opinion of itself.

The graveyard is the part nobody else seems to keep. It holds 1,017 startups that shut down, each confirmed by two independent pages and checked automatically, not by hand. A scheduled job adds new ones every six hours. The Objector is a second, stronger model whose only job is to argue against the idea; any approving line it produces is filtered out in code. We built it because a model asked about someone's idea tends to agree with them.

The stack is small and nearly free: a React front end on Cloudflare Pages, a Cloudflare Worker for the pipeline, D1 for study data, and MongoDB Atlas for the graveyard. Mistral models do the extraction and the objections, with Groq as a fallback, and TinyFish does the web search and page fetching.

## What we threw away, and what broke

VistaDex is not the first thing we built. We started with a handheld device that would let experienced technicians record repair demos for apprentices, then switched to the course brief. Our first take on the brief was a claim-checking tool for enterprise documents, with a six-condition study planned around it. Then we saw that GikaGraph, co-organiser of the APPCAIR JAW 2026 hackathon we had won, already ships per-requirement confidence labels with cited evidence. Rather than build a weaker copy, we dropped it and kept the part that had kept proving itself: AI telling us an idea was new when it wasn't.

Some of what went wrong after that taught us more than what went right.

**The checker confirmed the founder's own product.** In a live report for our flatmate bill-splitting idea, VistaDex took "the app charges ₹99 a month" as a claim to search. It found Google Play Pass at ₹99 and counted that as support. It also "confirmed" that the app splits rent and bills by finding a UK bills service. Both were technically pages that matched, and both were nonsense. Since 28 Nov, claims about the founder's own product are dropped before searching, and every claim is searched together with the markets the idea names.

**One study idea never finished.** A live run of our mock-interview idea took 388 seconds, past the 240-second limit in the browser, so participants assigned to it simply could not complete the VistaDex part. We retired it, kept its data separate, and replaced it. The server now ends any run at 150 seconds and returns what it has, marking the rest as unchecked, instead of failing.

**Waiting changed the experience.** Runs that check every source take anywhere from 20 seconds to over a minute. We added an honest progress bar and a three-question quiz about famous shutdowns (Vine, Juicero, Quibi) so the wait felt less like a stall.

**A test session nearly gave us a result.** On 28 Nov our console's paired-results table showed p = 0.047 for confidence change. It turned out to be counting one of our own test codes; without it the figure was 0.094. Participants also typed codes like "Its P50", and on one day two people were handed the same code a minute apart. We fixed all three in the analysis code and noted each fix in the study notes.

**The score moved.** We first refused to show a single score at all, then decided in October to add one, as long as every input and weight behind it sits one tap away. In November we moved a "Before you rely on this" note above the score, so readers see what was checked before a number can anchor them, following Amershi et al.'s guidelines for human-AI interaction.

## How we tested it

We wanted to know two things. Does a report that shows its evidence change how people judge an idea differently from a chatbot? And do they actually open the evidence it shows them?

So every participant judged the same startup idea twice: once with an AI chatbot of their choice, once with VistaDex. Comparing each person with themselves cancels out a lot of noise, like how much they already know about the market or how much they like AI. To stop the first tool from colouring the second, the order alternated with the participant's code number: odd codes started with the chatbot, even codes with VistaDex. (Our first few participants, before we added this, all did the chatbot first.) That is counterbalancing, the standard fix for order effects in within-subjects experiments.

*Figure 2: each person judged the same idea twice, in alternating order.*

In the chatbot part, participants copied one fixed prompt into the chatbot they normally use and pasted the whole answer back to us. They used Claude (7 people), ChatGPT (6), Gemini (5), Copilot (1) and one other. Ideas came from a short list we wrote, each with checkable claims planted in it, such as "no such tool exists" or a market-size figure. Participants could also bring their own idea.

Here is one of the study ideas, exactly as participants saw it. Each sentence is a claim VistaDex has to check, and some were planted to be wrong or uncheckable:

> We are building an app that splits rent, electricity and internet bills between flatmates and collects each share automatically over UPI, at ₹99/month. No app handles shared rent and bills for flatmates in India. India's residential rental market is worth $20B. Our moat is partnerships with 30 housing societies in Bengaluru.

"No app handles this" is the kind of sentence a chatbot tends to repeat back. "Worth $20B" needs a source. "Partnerships with 30 housing societies" can't be checked from the web at all, so the honest answer is "unverified".

What we measured in both parts:

- **Confidence in the idea**, on a 0 to 100 slider, before and after
- **Trust, usefulness, "helped me see what to verify" and effort**, each on a 1 to 7 scale
- **Sources they say they checked**, and what their judgement was based on
- **Evidence links actually opened**, logged by the app
- **Agree or disagree on each claim** in the VistaDex report
- **Six head-to-head questions** at the end: chatbot, VistaDex, or about the same

We analysed the pairs with the Wilcoxon signed-rank test, because the data is paired, small and not normally distributed. We fixed the primary measure in advance: confidence change, VistaDex minus chatbot. Everything else is secondary and corrected with Holm's method, which raises the bar when you run several tests at once. As a rough guide, a p-value under 0.05 is the usual line for "probably not chance".

Nothing was recorded before a participant accepted the Welcome notice. No names were stored, anyone could delete their data, and our own test sessions are excluded from every number below.

## What we found

28 people registered for the study, 20 finished at least one part, and 18 finished both. That is our sample: 18 complete pairs, collected over the last week of November. Half did the chatbot first and half did VistaDex first, and the order made no measurable difference (Mann-Whitney p = 0.66).

### Chatbots made people doubt the idea; VistaDex didn't move them

*Figure 3: confidence change per person (data: `data/confidence-change-pairs.csv`).*

After reading the chatbot's answer, 13 of 18 people were less sure of the idea than before. After VistaDex, the changes cancelled out: 7 went down, 7 went up, 4 stayed put. Compared person by person, VistaDex left confidence a median 10 points higher than the chatbot did (Wilcoxon signed-rank, 14 non-zero pairs, p = 0.033).

We are careful with this one. The slider started at 50, and in 10 of the 18 VistaDex parts people never moved the "before" slider. If we keep only the 8 people who did, the difference is too small to test (p = 0.69). So the safer reading is narrower: by the end, people felt better about the idea after VistaDex than after the chatbot (53 vs 39 out of 100 on average, p = 0.025), and why is still an open question. One possibility is that a chatbot's paragraph of risks reads as a verdict, while a report of individually labelled claims does not.

### They trusted VistaDex more and called it more honest

*Figure 4: the six head-to-head questions (data: `data/comparison-preferences.csv`).*

Trust in the assessment was higher for VistaDex (5.3 vs 4.7 out of 7, p = 0.036). The clearest result was honesty: 16 of 18 said VistaDex was more honest about what it didn't know (sign test, p = 0.001). That one survives correction for multiple tests; the trust difference does not, so treat it as a lead, not a finding.

### Almost nobody opened the evidence

This is the result we keep coming back to. Every claim in a VistaDex report has its sources one tap away. Out of 20 people who finished the VistaDex part, 3 opened any of them. The other 17 never tapped a single link, and the median report was read for under three minutes.

When we asked what their judgement was based on, 16 of 18 said "what the tool said" after VistaDex, and only 4 said "sources I opened". Two people reported checking one or two sources while the logs show they opened none. People trusted the report more because it showed evidence, not because they looked at it. That is "verification substitution", feeling surer while checking less, the effect our project set out to look for, and it echoes Kim et al. (CHI 2025), who found that showing sources made people ask fewer follow-up questions.

### People pushed back on bad news more than good

We asked participants to agree or disagree with each verdict in their report. They accepted 76% of "confirmed" verdicts (29 of 38) but only 60% of "contradicted" ones (6 of 10) and 55% of "unverified" ones (24 of 44). They were quicker to accept evidence for the idea than against it, though with only 10 votes on contradicted claims we can't call that settled. The label itself was mostly understood: 17 of 24 read "unverified" as honest uncertainty rather than a system failure.

### What the chatbots left out

We compared each pasted chatbot answer with the same person's VistaDex report. The chatbots raised 73% of the claims VistaDex checked, so they were not missing the obvious. But they named only 13% of the competitors VistaDex found and 7% of the shut-down startups, and one answer in five handed down a verdict such as "promising" or a score out of 10.

## What this doesn't show

Eighteen pairs is a small study, and we would rather say so than let the charts imply more.

- **Confidence change is not calibration.** We know whether people felt more or less sure, not whether they moved toward the right answer. That needs an answer key for each study idea, written from sources before looking at the votes. We built the analysis for it, but the key is not filled in yet, so we report no appropriate-reliance numbers.
- **The sliders started at 50.** In 10 of 18 VistaDex parts the "before" slider was never moved, which weakens the confidence-change result.
- **Who took part.** Mostly students and early founders we could reach, plus a few investors, recruited by the four of us. They are not the accelerator staff and VC analysts VistaDex is meant for.
- **The chatbot was not one chatbot.** People used their own tool and plan, with or without web search. That is realistic, but it adds noise, and copying an answer often strips its links, so we undercount the chatbot's sources.
- **The app changed during the study.** The 18 pairs span several versions of VistaDex, including the fix for own-product claims on 28 Nov. Every version change is logged, but the groups are too small to compare.
- **Reports are live.** Two people with the same idea could see slightly different claims, because the web and the models change from run to run.
- **The graveyard is checked by machines.** Every entry needs two independent pages, but no one on the team has hand-checked all 1,017 of them.

## Lessons you can use

If you are building or testing an AI tool that shows its evidence, here is what we would tell you.

1. **Test against what people already use.** Our baseline was each person's own chatbot, not a straw man. If VistaDex couldn't beat that, there would be no point building it.
2. **Log what people do, not just what they say.** Two participants told us they checked sources; the logs say they opened none. Without the click logs we would have reported the opposite of our main finding.
3. **Look at your raw data before you believe a p-value.** A single test code turned p = 0.094 into p = 0.047. Read the actual rows.
4. **Let code decide, and let models argue.** Every status in VistaDex is a count of independent sources computed in code. That is what lets us say "unverified" honestly instead of letting a model sound sure.
5. **Showing sources is not the same as people reading them.** Plan for that in the interface, not just the pipeline.

## What we'd do next

The finding we didn't expect is the one we most want to act on. We built VistaDex so people could check the evidence themselves, and they trusted it more without checking. Showing sources is not the same as getting people to read them.

- **Fill in the answer key** for the study ideas and report how often people relied on VistaDex when it was right, and overrode it when it was wrong.
- **Bring the evidence closer.** Today the deciding quote sits one tap away. We want to test putting it inline next to each status, and see whether people read it or skim past it.
- **Recruit the people it is for.** Twenty-plus pairs with accelerator reviewers and investors, rather than mostly students.
- **Better graveyard matching.** Matching is plain text similarity today; sentence embeddings are next.

Try it at [vistadex-app.pages.dev](https://vistadex-app.pages.dev/). The code is on [GitHub](https://github.com/MagnumSolis/VistaDex-Chronicles).

VistaDex was built for BITS F364 Human-AI Interaction at BITS Pilani, taught by Prof. Siddharth Mehrotra, by Aditya Pradhan (lead, architecture and backend), Kushagra Agnihotri (LLM and retrieval), Lakshit Tanwar (front end and the study) and Richeek Mishra (outreach). [Group ID]
