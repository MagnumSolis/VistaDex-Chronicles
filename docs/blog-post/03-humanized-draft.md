# VistaDex: we showed people the evidence, and almost nobody looked

We created VistaDex, which evaluates a startup idea statement by statement, showing the source behind each judgment in one click. Then we got 18 individuals to evaluate the same startup idea both with an AI chatbot that they usually use, and VistaDex.

They trusted VistaDex more. 16 out of 18 individuals thought that VistaDex was more transparent about what it didn't know, and on average people ended up more confident in the idea after VistaDex than after the AI chatbot. Yet, out of the 20 individuals who used VistaDex, only 3 accessed any sources. They trusted the provided evidence without even reading it.

This post will discuss the reasons we created VistaDex, how it works, what went wrong and what implications it has for designing AI systems that provide citations to their claims.

## Asking a chatbot whether an idea is new

This semester we conducted an unintentional repetition of the same experiment again and again. In addition to the course project, Aditya tried to find a startup idea, and every few days a chatbot suggested a startup idea with conviction and authority such as approval-fatigue monitoring for AI agents, chip-design AI, red-teaming as a service, generic idea validation.

Each time one hour of manual research resulted in finding several companies already doing what we had been suggested. Chip design AI included ChipAgents (funded more than $130 million), Synopsys. Red teaming was offered by HackerOne, Lakera and Confident AI. Idea validation was offered by Preuve AI, IdeaProof and ValidatorAI, some of them operating from 2022.

These suggestions were never obviously wrong. They seemed to be reasonable and reliable but provided no opportunity for validation. This is our course question: trust calibration. It means that the level of trust one puts in an AI's suggestion should be proportional to how reliable the suggestion is. Our course task, Project 14, required us to find signals of trust calibration of AI assistants. We decided to create a tool for validating an answer to a question often asked to chatbots: is this startup idea new, and is it worth building?

## What we built

The VistaDex service starts off from an idea and delivers you a report to verify line-by-line, not a paragraph you will need to believe as it is. You just state your idea using a short template that includes the name, pitch, problem, solution, moat, and target markets for it. About a minute later you get a single page containing all of the claims mentioned in your pitch, what the Web has to say about each, failed startups who tried similar things, and the strongest objections to your idea.

*Figure 1: the VistaDex pipeline.*

Our rule from day one: the language models read and make arguments, but they do not decide. In stage 2, the model merely determines whether the pulled website agrees or disagrees with the statement, and must provide a quotation from the page, verbatim. The code decides the verdict. Confirmed is when at least two independent websites agree with the statement and none disagree with it. Contradicted is when at least two independent websites contradict the statement, and none agree with it. Disputed is when the sources both agree and contradict. Unverified is any other combination, including no information, one source, or a provider that fails. So "confidence" in VistaDex is simply a number of independent sources, not the model's estimation of its own confidence.

The graveyard consists of 1,017 startups that closed, verified by two pages independently, using automatic verification, not manual. Every six hours a scheduled job adds new startups to the graveyard. The Objector is a second, stronger model whose only job is to argue against the idea. Any output from it that expresses approval will be filtered in code. We developed it because the answer of the model to the question about some person’s idea tends to be positive.

The stack is lightweight and practically costs nothing: a React app running on Cloudflare Pages, Cloudflare Worker for the pipeline, D1 for the study dataset, and MongoDB Atlas for the graveyard. Mistral does the extraction and objection tasks; Groq works as a backup. TinyFish takes care of the web search and page fetching.

## What we threw away, and what broke

The project we have called VistaDex isn’t our first idea. First, we started off by creating a handheld device that would let experienced technicians record repair tutorials for apprentices; then, we decided to proceed with the brief. Our first attempt to implement the brief was creating a claim checker for enterprise documents, which was going to be tested in a six-condition study. However, we realized that GikaGraph, the co-organizer of the hackathon APPCAIR JAW 2026 that we won has the similar function of assigning confidence levels with cited evidence per requirement. Instead of creating an inferior product, we discarded it, preserving only one element that consistently proved itself – AI telling us an idea was new when it wasn’t.

Sometimes things that didn’t go well taught us more than those that did.

VistaDex went looking for evidence on the founder’s own claim, "the app charges ₹99 a month". While reporting live on our concept of splitting bill amongst flatmates, VistaDex found Google Play Pass for ₹99 and considered this a valid match. The second claim "it splits rent and bills" was also "verified" using a bills splitting service from the UK. These were two pages which had absolutely no relevance but matched the searches made by the tool. From 28th November onwards, the product claim by the founder is filtered before conducting any searches on it, and every claim is searched together with the markets the idea names.

One of the research ideas was left unfinished. The execution of our mock interview research idea lasted for 388 seconds, exceeding the allowed 240-second limit in the browser; thus, participants assigned to it couldn't finish the VistaDex portion of the test. We dropped that idea, left all data collected through it aside and implemented a new one. Now the server stops any execution after 150 seconds and returns what it has, marking the rest as unchecked.

Waiting has become part of the experience. The checks for all sources take between 20 seconds and more than one minute. To make it feel like something productive rather than waiting, we've added a progress bar and three questions about shutdowns of some companies (Vine, Juicero, Quibi).

One testing session has almost led to a result. In our paired-results table in the console, on 28 Nov we got p = 0.047 for change of confidence. However, it happened because one of our test codes got counted as well; when excluding it, the value becomes 0.094. Our participants were typing some codes such as "Its P50", and there were also instances when two participants received the same code one minute apart from each other. All these issues were addressed in the analysis code and recorded in the study notes.

The scoring changed. We did not want to provide any score initially but eventually decided to do it in October, provided that all inputs and weights used are just a tap away. In November, we moved a message "Before you rely on this…" above the score, so readers see what was checked before the number can anchor them, following the guidelines for human-AI interaction by Amershi et al.

## How we tested it

There were two questions in our research. Does a report presenting its evidence differ from a chatbot in influencing judgments on an idea? And do users open evidence shown in it?

Thus, each participant evaluated the same idea for the startup twice: once using an AI chatbot of their choice, once using VistaDex. By comparing results of each individual with themselves, many irrelevant factors are controlled: prior knowledge about the market and attitudes toward artificial intelligence. In order not to influence the second tool with the first one, the order was reversed according to the code number of each participant: for odd code numbers – the order started with the chatbot; for even code numbers – with VistaDex. (The first several participants, before we introduced this technique, performed the task with the chatbot first.) This is called counterbalancing, the standard fix for order effects in within-subjects experiments.

*Figure 2: the study flow.*

As for the chatbot task, participants had to type in the same prompt into the chatbot they regularly use and then copy-paste their answers back to us. Claude (7 participants), ChatGPT (6 participants), Gemini (5 participants), Copilot (1 participant) and one more were used. The ideas came from a short list we wrote, each with checkable claims planted in it, for example "no such tool exists" or a number for the market size. Participants could also bring their own idea.

We measured the same things in both parts: confidence in the idea (on a 0 to 100 sliding scale) before and after; trust, usefulness, "helped me see what to verify", and effort (on a 1 to 7 scale); sources claimed to have been checked and what their judgement is based on; evidence links clicked and tracked by the app; agreement/disagreement with each claim from the VistaDex report; and six questions at the end of the study, rated as either chatbot, VistaDex or about the same.

We performed the Wilcoxon signed-rank test on the pairs as we have paired data that is small and not normally distributed. We pre-specified the primary outcome of interest: the confidence change, VistaDex minus chatbot. All others are secondary outcomes and are adjusted using Holm’s method that adjusts the significance threshold for multiple testing procedures. A general guideline would be p < 0.05 as the cut-off level for "probably not chance".

Nothing was recorded before a participant accepted the Welcome notice. None of the names were collected; anyone could delete their data; and our own test sessions are not included in any of the figures below.

## What we found

28 people registered for the study, 20 completed at least one trial, and 18 completed both. Thus, we have a sample of 18 pairs obtained within the last week of November. Half of the participants performed the chatbot version first and the other half – VistaDex, and this order had no measurable impact on results (Mann-Whitney p = 0.66).

### Chatbots made people doubt the idea; VistaDex didn't move them

*Figure 3: confidence change per person (data: `data/confidence-change-pairs.csv`).*

Every grey line in the graph represents one person. The left part represents the change in confidence after chatbot intervention, while the right part represents the change after VistaDex intervention. The blue line connects the two medians.

After looking through the chatbot's response, 13 out of 18 participants became less confident about the idea. With VistaDex, everything balanced out: 7 went down, 7 went up, and 4 remained the same. Comparing each person with themselves, VistaDex left confidence a median 10 points higher than the chatbot did (Wilcoxon signed-rank, 14 pairs with non-zero differences, p = 0.033).

This one requires more caution. The slider started at 50, and in 10 out of 18 VistaDex parts participants never moved their "before" slider. Restricting ourselves to those 8 participants who did change their positions, the difference becomes non-significant (p = 0.69). So, the safer conclusion is the following one: by the end, people felt better about the idea after using VistaDex rather than after having a conversation with the chatbot (53 vs 39 out of 100, on average, p = 0.025), and the reason is unknown. One explanation could be that a chatbot's paragraph of risks looks like a verdict, and a report of labeled claims does not.

### They trusted VistaDex more and called it more honest

*Figure 4: the six head-to-head questions (data: `data/comparison-preferences.csv`).*

More trust was found in the VistaDex assessment (5.3 compared with 4.7 on average, out of 7, p=0.036). The most obvious finding was honesty: 16 out of 18 subjects rated VistaDex more honest concerning what it did not know (sign test, p=0.001). Honesty holds up against multiple testing; the trust difference does not, so it should be treated as a lead rather than a finding.

### Almost nobody opened the evidence

This is our main finding, the one we always go back to. Each claim in a VistaDex report has a source one tap away from it. Of the 20 who completed the VistaDex section, only 3 opened any of them. All 17 others tapped no link at all, and the median report was read in less than 3 minutes.

Upon being questioned regarding the basis of their judgement, all but 2 out of 18 responded with “what the tool said” for VistaDex, and only 4 out of 18 responded with “sources I opened”. Two participants claimed to have checked 1-2 sources when their log file shows that they did not open any source. Participants trusted the report more because they could see that evidence existed, not because they looked at it. This is "verification substitution", feeling surer while checking less, and it is precisely what our project set out to look for. It echoes Kim et al. (CHI 2025), who found that showing sources made people ask fewer follow-up questions.

### People pushed back on bad news more than good

For each verdict given, the participants were asked to say whether they agreed or disagreed with the verdict. Participants agreed with 76 percent of "confirmed" verdicts (29 out of 38), 60 percent of "contradicted" verdicts (6 out of 10), and 55 percent of "unverified" verdicts (24 out of 44). It appears that participants were more likely to accept evidence for the idea than evidence against it, although with only 10 "contradicted" verdicts, we can’t call that settled. The label itself was mostly understood: 17 of 24 read "unverified" as honest uncertainty rather than a system failure.

### What the chatbots left out

Each pasted chatbot response was compared to the corresponding VistaDex analysis. The chatbots raised 73 percent of the claims VistaDex checked. Thus, there was no problem with identifying the "obvious" aspects. However, they mentioned only 13 percent of all competitors identified by VistaDex and 7 percent of shut-down startups; furthermore, one response in five gave an assessment like "promising" or a score out of 10.

## What this doesn't show

Eighteen pairs is a tiny sample size, and we would prefer to admit it than let the graphs imply more.

Confidence change is not calibration. We know how confident the respondents were before or after, not whether they shifted toward the correct answer. This requires the construction of an answer key for every study idea, based on sources before seeing the results. We have set up the analysis for that, but the answer key is not yet completed, so we do not give any numbers for appropriate reliance.

The sliders started at 50. In 10 of 18 VistaDex parts, the "before" slider remained unchanged, which weakens the confidence-change result.

Participants in the study. Primarily, students and start-up founders within our grasp, plus some investors, recruited by the four of us. They are not the accelerator staff and venture capital analysts that VistaDex is intended for.

The chatbot is not just one chatbot. People use their own tool and strategy, with or without web search. This is realistic but introduces noise, and copy-pasting an answer often strips its links, so we undercount the chatbot’s sources.

The app was evolving over the course of the experiment. All 18 pairs represent various versions of VistaDex, including the fix for claims about own products on 28 Nov. Each version update is recorded but there are too few samples to compare the groups.

Reports are live. Two people coming up with the same idea might receive different claims due to variations in the web or the model itself in each run.

The graveyard is machine-reviewed. Every entry requires two independent webpages, but no one on our team checked all 1,017 entries by hand.

## What we'd do next

It’s the surprising result that is also the most actionable. VistaDex was designed to enable users to verify the evidence themselves, but they trusted it more without checking. Citations are not the same as reading citations.

Complete the answer key for the study ideas, and report how often people relied on VistaDex when it was right, and overrode it when it was wrong.

Get the evidence closer. Right now the relevant quote is a single click away. We want to test putting it inline next to each status and see whether people read it or skip over it.

Test the right users. Twenty-plus pairs with accelerator reviewers and investors, rather than mostly students.

Improved graveyard matching. Right now the match is just text similarity; sentence embeddings will follow.

Try it at [vistadex-app.pages.dev](https://vistadex-app.pages.dev/). The code is on [GitHub](https://github.com/MagnumSolis/VistaDex-Chronicles).

VistaDex was built for BITS F364 Human-AI Interaction at BITS Pilani, taught by Prof. Siddharth Mehrotra, by Aditya Pradhan (lead, architecture and backend), Kushagra Agnihotri (LLM and retrieval), Lakshit Tanwar (front end and the study) and Richeek Mishra (outreach). [Group ID]
