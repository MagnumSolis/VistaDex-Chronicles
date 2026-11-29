# Plan v3: paper rewrite, live-site demo video, teaser

This plan is written to be executed step by step at lower effort. Each phase has inputs, method, outputs and a
done-check. Do the phases in order; A and B gate everything else. Never push without the user's explicit "push"
(CLAUDE.md). Participant data, recordings and renders stay in the scratchpad, never in the repo.

`S=/tmp/claude-0/-home-user-VistaDex-Chronicles/454511c5-587e-54ca-8e98-6a80c530d88f/scratchpad` (create `S/v3/`).
If the scratchpad was cleared, re-export the data (B1); the fonts are in `web/node_modules/@fontsource`.

---

## What the user asked for (the acceptance criteria)

1. **Video:** far fewer zooms and slower, calmer camera; better editing, informed by how good SaaS demos are made.
2. **Video:** recorded on the **live website** (`https://vistadex-app.pages.dev/`) with a **real live run**. No line
   saying "demo mode", "offline", "sample set" or "mock". Nothing in the video, captions, credits, file names or
   metadata says the narration is synthetic.
3. **Paper:** looks professional; figures sized and placed correctly; clear structure like the first draft
   (explicit research questions, findings stated up front); updated data; better, intuitive plots.
4. **Teaser** rebuilt from the new footage in the same calm style.

Facts checked while planning (29 Nov 2026):
- The console export works through the session proxy (no browser sign-in). It held 3,645 events and 51 sessions,
  **only 1 event more than the v2 analysis**. So the numbers barely change unless more sessions come in. Re-export
  at the start of execution and note the snapshot date in the paper.
- Live site `vistadex-app.pages.dev` is **blocked by this session's network policy** (curl status 000); the
  proxy Worker is reachable. The Worker has `ACCESS_REQUIRED = "false"`, so a public run needs no access code.
- CHI 2027 Posters: ACM Master Article template, **single column**, **≤ 4 pages excluding references**, anonymous,
  due 21 Jan 2027 AoE; the appendix does not count. The accepted version becomes two-column (sigconf).
- Text widths: manuscript 430 pt (5.95 in); sigconf column 241 pt (3.34 in), full width 506 pt (7.0 in).

---

## Phase A — Setup (≈15 min)

A1. Ask for network access to the live site: `get_environment`, then `update_environment` adding exactly
    `vistadex-app.pages.dev` (one sentence in chat first: what and why). If declined: stop the video phases and
    tell the user; the paper phases still run.
A2. Check: `curl -sI https://vistadex-app.pages.dev/` returns 200; open it in Playwright and screenshot Home.
A3. Video tooling: in `S/v3/remo/` create a Remotion project (`npm init -y; npm i remotion @remotion/cli
    @remotion/renderer react react-dom`). Point it at the preinstalled browser
    (`Config.setBrowserExecutable("/opt/pw-browsers/chromium-*/chrome-linux/chrome")`, find the real path with
    `ls /opt/pw-browsers`). Render a 2-second test composition. Remotion is free for individuals and teams of up
    to 3 people at a for-profit company; a student team qualifies. Fallback if Remotion fails within 20 min:
    keep `paper/video/compose.py`, but switch it to the static-shot rules in Phase F (no auto-zoom camera).
A4. Optional reference skill: try `npx skills add remotion-dev/skills` (or fetch remotion.dev/docs/ai/skills). If it
    is blocked, skip it; the rules below already cover what we need.
A5. Restart the dev server only if needed for local checks (`npx vite --port 5173`, background); the recording
    itself uses the live site.

Done when: the live site loads in Playwright and Remotion renders a test clip (or the fallback is chosen).

---

## Phase B — Data refresh and analysis (≈60 min)

B1. Export `events` and `comparisons` (`/export?table=…&full=1`, token injected by the proxy; never put the token
    in a URL or a file in the repo) into `S/v3/data/`. Record the snapshot time, row and session counts.
B2. Run the console analysis (`analysis/study_analysis.mjs`, which uses `worker/src/research-join.js`) and
    `paper/scripts/deep_analysis.py S/v3`. Inclusion rules unchanged: complete pairs, TEST codes excluded,
    the version kept as a column.
B3. **Single source of truth for numbers.** Extend `paper/scripts/` with `stats.py` that writes
    `paper/generated/numbers.tex`: one `\newcommand` per number used in the text (e.g. `\NPairs`, `\ConfChatPre`,
    `\PrimaryP`, `\HonestK`). The paper never types a number by hand. Also write `paper/generated/table1.tex`.
    Aggregates only, no per-participant rows (safe to commit).
B4. Analyses (pre-specified = from docs/STUDY-PROTOCOL.md §7; label everything else *exploratory*):
    - **H1 (primary):** Wilcoxon signed-rank on confidence change (VistaDex − chatbot); rank-biserial r with a
      bootstrap 95% CI (10,000 resamples, seed 1).
    - **Sensitivity for H1:** (a) only pairs whose VistaDex "before" slider was moved off 50; (b) "confidence after"
      instead of change; (c) a linear mixed model `confidence ~ tool × time + order + (1|participant)`
      (statsmodels MixedLM) as a robustness check. Report all three, whatever they show.
    - **H2 evidence use:** runs with sources expanded / source page opened / breakdown opened / any inspection;
      self-report versus logged behaviour.
    - **H3 labels:** agree / not sure / disagree by claim status; within-run exact sign test (confirmed vs
      unverified); permutation test on the status × vote table.
    - **H4 (association only):** confidence change by "opened evidence" (Mann-Whitney, Cliff's δ, CI).
    - **H5 preferences:** six forced choices, exact binomial against 50/50, Holm across the six.
    - **Secondary family** (trust, usefulness, effort, time): Wilcoxon, Holm across the family.
    - **Exploratory:** prior AI trust × chatbot change (Spearman with CI); contradicted-claim count × change;
      chatbot answer features from `comparisons` (length, URLs cited, verdict phrases, hedges per 1,000 words)
      × change; order effects; first-part-only between-subjects comparison; quiz, section dwell, flags.
B5. Qualitative: group the open answers ("why") into themes with counts, one short anonymous quote per theme
    (no idea text). Mark it "first-pass, to be verified by two team coders" (TODO(team)).
B6. Update `paper/INSIGHTS.md` from the generated numbers (same sections, refreshed).

Done when: `numbers.tex` and `table1.tex` regenerate from one command and every number in INSIGHTS.md matches.

---

## Phase C — Figures (≈60 min)

Rules for every figure:
- Generate each at its **final printed size** (no scaling in LaTeX): `--width 5.95` (manuscript) and `--width 7.0`
  (sigconf full width), the same script with a width flag; LaTeX picks the file for the build.
- Font: Linux Libertine/Libertinus to match acmart (`fonts-linuxlibertine` or the TeX Live OTF), 8–9 pt, never
  below 7 pt at print size. Vector PDF with embedded fonts; a PNG copy at 300 dpi for previews.
- Colour: one encoding for the whole paper. **Chatbot = #E69F00 (orange), VistaDex = #0B3B2C (deep green)**
  (Okabe–Ito-safe, different in lightness too). Label series directly on the lines (no separate legend).
  Claim statuses use the product's status palette **with the label written on the bar**.
- Each panel gets a one-line takeaway as its title ("The chatbot lowered confidence; VistaDex did not"), with the
  axis labels in plain words, n shown, and the error bars defined in the caption.
- Read the `dataviz` skill before writing the chart code.

Figures (5 data panels in 2 figures, plus the system figure):
- **Fig 1, the system:** a live-site report screenshot (from Phase E, captured at deviceScaleFactor 2), cropped to
  summary + one claim with sources open. Add 4 numbered callouts (① claims and labels, ② two-source evidence,
  ③ leads to check, ④ score breakdown), explained in the caption. Width = text width; height ≤ 35% of a page.
- **Fig 2, confidence (3 panels in a row):**
  (a) *Paired slopes*: every participant's before→after as a thin line, one small panel per tool, the mean as a thick
  line with a 95% CI band. Shows directly "chatbot lines fall, VistaDex lines spread both ways".
  (b) *Prior AI trust vs change*: scatter with light jitter, one fitted line per tool, ρ printed beside each line.
  (c) *Opened evidence vs not* (VistaDex change): dots for each person, the mean ± CI, n under each group, a
  zero line.
- **Fig 3, labels and preferences (2 panels):**
  (a) 100% stacked horizontal bars of agree / not sure / disagree per claim status (confirmed, disputed,
  unverified, contradicted), percentages written inside segments ≥ 8%.
  (b) Diverging bar chart of the six preferences: chatbot to the left, VistaDex to the right, sorted by margin,
  counts at the bar ends, Holm-adjusted p in a right-hand column.
- **Fig 4, study design (small):** a TikZ diagram (two counterbalanced orders, measures at each step), placed
  inline in the Study section.

Done when: all figures open at 100% zoom with crisp text and no clipped labels, and match the colour rules.

---

## Phase D — Paper rewrite (≈90 min)

D1. **Two builds from one source** (`paper/Makefile` or `build.sh`):
    - `submission` → `\documentclass[manuscript,review,anonymous]{acmart}` (what CHI requires; the line numbers
      come from `review` and are expected by reviewers), ≤ 4 pages before references, figures sized 5.95 in.
    - `preview` → `\documentclass[sigconf]{acmart}`, two-column, non-anonymous with team placeholders: the
      publication look, used for the course final report (due 15 Dec) and for reading. Figures as `figure*`
      at 7.0 in. Switch with `\newif\ifsubmission`, set from the build command.
    Add `paper/generated/` to the build; keep LaTeX artefacts ignored.
D2. **Structure** (restores the first draft's clarity; page budget for the submission build):
    - Abstract (≤ 150 words): problem, system, study, three results, implication.
    - 1 Introduction (½ p): the problem, the gap, **RQ1** (does judgement follow evidence or authority?),
      **RQ2** (do people use the evidence?), **RQ3** (how do they perceive the two tools?), three contributions as a list.
    - 2 Related work (⅓ p): run-in bold heads — appropriate reliance and automation bias; explanations and
      cognitive forcing; LLM uncertainty and verification.
    - 3 VistaDex (½ p + Fig 1): the five pipeline steps as a numbered list, the three design rules (two-source
      labels, absence never scores as good, score computed in code).
    - 4 Study (½ p + Fig 4): design, participants (one compact table or a sentence), procedure, measures,
      analysis plan (pre-specified vs exploratory, Holm).
    - 5 Results (1¼ p + Fig 2, Fig 3, Table 1): one subsection per RQ; each opens with a **bold one-sentence
      finding**, then the statistics, then the caveat. Table 1 = all measures, chatbot vs VistaDex (median [IQR]),
      test, p, Holm p, effect size with CI.
    - 6 Discussion (½ p): what "better" means here (judgement following evidence, not confidence moving);
      three numbered design implications; limitations (n, self-selected, no answer key, slider default, single
      session).
    - 7 Conclusion (2–3 sentences). References. **Appendix** (not counted): full robustness results,
      exploratory analyses, the qualitative themes table, procedure details.
D3. Style: short paragraphs (≤ 6 lines), one claim per paragraph, numbers via macros, no "significant" without
    the test, effect sizes always beside p. No status-colour text in the paper body.
D4. Keep the red `\todo{}` markers for team-only items: stakeholder findings, ethics approval number, coding by
    two coders, acknowledgements and the **ACM generative-AI disclosure** (ACM policy asks authors to disclose
    AI help with writing; the team decides the wording).
D5. Checks: `latexmk` with no errors and no overfull boxes > 2 pt; `pdffonts` shows every font embedded; page
    count ≤ 4 before references in `submission`; every figure referenced in the text in order; references
    verified with the team (TODO list in README).
D6. Update `paper/README.md` (two builds, how numbers are generated).

Done when: both PDFs build; a page-by-page render (`pdftoppm -r 60`) looks balanced: no figure floating away
from its section, no half-empty page, captions directly under figures.

---

## Phase E — Live recording (≈60 min)

**Capture method (the key change).** v2 recorded in real time and moved a virtual camera afterwards. v3 captures
a **storyboard of deterministic shots** from the live site and does all timing in the edit:
- *Real-time clips* (CDP screencast, as v2) only for live machinery: typing the first two fields and the run progress.
- *Frame-stepped scrolls*: for each scroll, set `window.scrollTo(0, y(t))` with an ease-in-out curve and take a
  viewport screenshot per frame (30 fps). Sticky headers and the jump-nav stay exactly as the browser draws them.
- *Stills and state changes*: one screenshot before and one after each click (sources expanded, breakdown open).
  The cursor and click ripple are drawn in the edit, so the stills are clean.

Settings: layout **1280 × 720 CSS px** (desktop navigation). Stills and scrolls at `deviceScaleFactor: 2.5`
(3200 × 1800, downscaled in the edit, so they are very crisp). Screencast at viewport 1600 × 900 with body
`zoom: 1.25` (the same 1280-px layout, native 1600 × 900 frames). JPEG quality 92.

Steps:
E1. Choose the idea. Prefer MinuteMate (narration and figures already use it). Do a **pre-flight run on the live
    site, recorded from the start** (that recording supplies the genuine progress footage). Check the report:
    ≥ 5 claims, at least one contradicted or disputed claim with sources, competitors, ≥ 1 graveyard lead,
    objections, score breakdown. If it is weak, try one other study idea. **At most 3 live runs in total** (daily cap).
E2. Welcome notice: choose "Use without recording". Log all network requests in Playwright and **assert zero
    POST /events**, so the recording never enters the study data. Do the recording after the B1 export.
E3. Write `S/v3/report.json` (the live report as rendered: claims, labels, source counts, score parts) to drive
    the script, so the narration only describes what the screen shows.
E4. Capture the shot list below; name assets `NN-shotname/`. Keep the real run time (shown in the edit as
    "about a minute, shortened here").
E5. Also capture: the Reports page with the new run, a 2x screenshot for Fig 1, and 3–4 clean stills for the teaser.

Done when: every shot in the list has its assets, there are zero /events posts, and the report contains no
sample or mock labels.

---

## Phase F — Edit (≈2 h)

**Editing rules, from the references (Loom, Supademo, FocuSee and Screen Studio guidance; Notion and Linear launch
reels; the critique of late or over-eager auto-zoom):**
1. **Default framing is the whole app, static.** The app sits in a "window" 1600 × 900 at (160, 36) on the
   deep-green page colour (#0B3B2C), 20 px corner radius, no shadow. The bottom band (144 px) holds the captions
   and a small chapter eyebrow.
2. **At most 3 push-ins in the whole demo**, each ≤ 1.2×, eased in over 0.8 s, held ≥ 3 s, then cut or eased out.
   Only for text that is unreadable otherwise (the source quote, the score formula). The window frame stays
   fixed; only its contents scale.
3. **One motion at a time:** scroll, cursor or push-in, never two together. No pans while zoomed.
4. **Scrolls** are eased (cubic in-out), ≤ 700 px/s at output scale, and followed by a hold of ≥ 2.5 s, longer
   than the line being spoken about it.
5. **Show, then say:** the cursor reaches a control, the narration names it, then the click happens (FocuSee:
   never click before describing the action). The cursor is large, follows smooth curves, and is hidden when idle.
6. **Highlight instead of zoom:** a lime (#CBEF6A) rounded outline fades in over 200 ms around the element (the
   same language as the product's walkthrough outline); optionally dim the rest to 70%.
7. **Shots are 4–10 s and cut on sentence boundaries.** Hard cuts within a chapter; a 300 ms crossfade between
   chapters. No whip pans, no spins, no motion blur.
8. **Lead with the outcome:** the report appears by 0:45 (guidance: show the result within the first 15–45 s).
9. Respect the brand: Fraunces for titles, Instrument Sans for captions, JetBrains Mono for numbers; scores are
   never coloured good or bad; no celebratory effects.

**Shot list (target 2:15–2:30, ≤ 330 words of narration):**

| # | t | Shot (type) | Narration intent |
|---|---|---|---|
| 1 | 0:00 | Title card: "Evidence before judgement", VistaDex wordmark (card) | Hook: is your idea new, or has it failed before? |
| 2 | 0:07 | Home page, static, one short scroll (scroll) | Chatbots answer fast and sound sure, but rarely show what they checked |
| 3 | 0:18 | Welcome notice; cursor to "Use without recording" (state) | You choose whether anything is logged |
| 4 | 0:24 | Form: title and pitch typed live, then jump cuts per field (real time + stills) | Describe the idea the way you pitch it |
| 5 | 0:38 | Run pressed, progress window live 4 s, then "about a minute later" (real time) | What it does while it runs: claims, sources, graveyard, Big Tech |
| 6 | 0:47 | Summary: hold, highlight "N claims checked in M sources" (still) | It says how much was checked before any number |
| 7 | 0:58 | Score breakdown opened, push-in #1 on one axis row (state) | Computed in code; inputs, weight, search boundary; "Not enough data" |
| 8 | 1:12 | Claims list, scroll, highlight one contradicted claim (scroll + still) | Four labels, word and icon; two-source rule |
| 9 | 1:26 | Show sources, push-in #2 on a quote (state) | The proof is one tap away |
| 10 | 1:38 | Leads to check (graveyard) (scroll + hold) | Leads to check, not verdicts: cause of death, shared words |
| 11 | 1:48 | Objections (hold) | Same space as the claims |
| 12 | 1:56 | Big Tech risk and the legal/market panels (scroll + hold) | Same two-source rule; says so when it can't produce something |
| 13 | 2:05 | Reports page (still) | Runs are saved in the browser; compare ideas |
| 14 | 2:11 | Findings card: three updated numbers from `numbers.tex` (card) | What the study found (honesty 16/18; people who opened the evidence became more careful) |
| 15 | 2:22 | End card: vistadex-app.pages.dev (card) | Never "good" or "bad": the evidence, and you decide |

The exact lines are written after E3, so they match the live report. Do not reuse the v2 lines about demo mode or
the sample set.

**Captions:** burned in (most viewers watch muted), ≤ 2 lines, ≤ 42 characters per line, Instrument Sans 34 px,
#EEF2E2 on the page colour in the bottom band (never over the app). Also export `.srt`/`.vtt` and a caption-free
render.

**Build:** Remotion composition 1920 × 1080, 30 fps, driven by `timeline.json` (shot assets, in/out, voice
line, highlights, push-ins). Shot duration = max(voice line + 0.6 s, the visual minimum). Render with H.264
CRF 16, yuv420p, and `+faststart`.

**QA (automatic + visual):**
- Script check over `timeline.json`: push-ins ≤ 3, max scale ≤ 1.2, no shot < 3 s, no overlap of scroll and
  push-in, scroll speed ≤ 700 px/s.
- A contact sheet (one frame per second) to review; check the first and last frame of each shot for jumps.
- `ffprobe`: 1920 × 1080, 30 fps, audio 48 kHz; loudness −16 LUFS integrated, true peak ≤ −1.5 dBTP.
- Grep the script, captions and metadata for "demo mode|mock|sample|offline|AI voice|synthetic|generated":
  must find nothing.

---

## Phase G — Voice and sound (≈40 min, partly in parallel with F)

G1. Same voice setup as v2 (Chatterbox, exaggeration 0.55, cfg 0.4; "VistaDex" synthesised as "Vista Dex").
    One file per line, ASR check (WER ≤ 0.08, otherwise regenerate up to 4 times), 150–160 words per minute,
    0.35–0.5 s pauses between sentences.
G2. Listen check: the first 10 s of each line through `ffmpeg -af ebur128`; regenerate lines with clipped starts
    or odd stress.
G3. Music: a calmer bed than v2 (warm pad + soft keys, ~84 BPM, no drums), generated in code with `music.py`;
    −30 LUFS under the voice, up to −22 on the cards, ducked with sidechain compression. Final mix −16 LUFS.
G4. If the user sends their own narration (FACECAM-GUIDE.md), it replaces G1 and the timeline is re-timed to it;
    a face circle goes bottom-right inside the page margin, never over the app window.

---

## Phase H — Teaser (≈30 min)

30 s, same rules, built from the v3 assets: hook card (3 s) → claims with labels (5 s) → contradicted claim with
its sources (5 s) → leads to check (4 s) → score breakdown (4 s) → finding card "16 of 18 said VistaDex was more
honest about what it didn't know" (5 s) → end card with the URL (4 s). No push-ins at all; text-led with music
and 3–4 short voice lines. Note for the user: the course announcement says the teaser is 30 s, the rubric says
2–3 min for the demo; the teaser stays 30 s.

---

## Phase I — Deliverables and wrap-up

- `S/v3/VistaDex-demo-v3.mp4`, `-clean.mp4`, `.srt`; `S/v3/VistaDex-teaser-v3.mp4`; `paper/main-submission.pdf`,
  `paper/main-preview.pdf`. Send the two videos and the preview PDF with SendUserFile.
- Commit (on `claude/charming-meitner-r2hv2c`, check the branch first): paper sources, scripts, `paper/generated/`
  (aggregates only), `paper/video/` scripts (Remotion source without node_modules). No media, no participant data.
  `paper/video/README.md` describes the scripts technically; the video itself carries no tooling credits.
- Report to the user: what changed, the snapshot numbers, the remaining TODO(team) items, and that the commits
  are waiting for "push".

## Time and risk

Total ≈ 7–8 hours of agent time. Risks: the live-site host is not approved (video blocked; paper continues);
a live run fails or times out (retry once, then use another study idea; a cache hit on a study idea is a real
live result); Remotion cannot use the browser (fallback: compose.py in static-shot mode); the 4-page limit
(move robustness analyses to the appendix first, then shorten related work).

---

## Addendum (user's second message, 29 Nov) — overrides the sections above where they differ

**Tools (all MIT; cloned for reading into `S/plan/refs/`, re-clone with `git clone --depth 1` if gone):**
- **Base the edit on `EveryInc/product-launch-video`** (Remotion scaffold + Claude Code skill). Follow its workflow:
  storyboard table first → one still per scene (`npx remotion still`) and fix clipping/layout → full render →
  **four critic passes on ~20 frames** (design/layout, text/readability at 720p, narrative/pacing, brand) →
  compile one revision list → re-render. Do the critic passes inline (no subagents unless the user asks).
  Its hard rules apply: real UI copy only, product visible within 3 s, all text readable at 720p, burned-in captions,
  give the most screen time to the one moment only VistaDex delivers (the labelled claim with its sources).
- **Borrow explainroo's sync idea:** run faster-whisper with `word_timestamps=True` on the final narration
  (synthetic or the user's) and trigger highlights, cursor clicks and push-ins on the word that names them.
  explainroo itself (`npx --yes explainroo`, docs: `explainroo docs cut`) is the fallback engine if Remotion fails.
- `diffusionstudio/launch-video`: reference only for code-built launch videos.
- **Do not adopt** the memex-lab skill's maximal-motion rules ("three motion properties per element", constant
  momentum): they contradict the brand's minimal-motion rule and the user's "not overwhelming". Its Gemini TTS
  skill is an optional voice (needs a Google AI Studio key via `request_credential` and the host
  `generativelanguage.googleapis.com`; it sends only the script text).
- repotovideo and shipvideo make kinetic-typography films from a repo, not UI walkthroughs: not used.
- Galleries (unfairly.ai launch videos, okara.ai launch library, repoclip.io, openfilm.dev) are blocked by the
  network policy. Optional: ask to allow them and write notes on 5 examples (hook, shot length, number of zooms)
  in `S/v3/references.md`. Not required.

**Camera and pacing changes:**
- The user allows zooms and cuts as long as the result is calm. Rule: **≤ 4 push-ins**, each ≤ 1.2×, motivated by
  text that would otherwise be unreadable, synced to the word that names it. All other Phase F rules stand.
- Alternate tempo: two short kinetic text beats (the hook and the findings card, 300–500 ms text entrances), slow
  readable holds everywhere else.
- **Product within 3 s:** shot 1 becomes the hook line over the live report (dimmed to 35%), not a plain card.

**Report choice (checked in the data):** live reports of the same idea differ between runs (idea E gave 3–7
claims), so the report is not known in advance. Candidates whose live reports showed all four labels: study
idea C (AI mock-interview platform: 5 claims, 24 sources, 6 competitors, 2 graveyard leads) and idea E
(flatmate rent and bill splitter). Order: try MinuteMate live first; if its report lacks a contradicted or
disputed claim, use idea C, then E. **The final script is written only after this run.**

**Narration branch (the user decides; ask once, at the end of Phase E):**
- *Own voice and face (recommended):* after E3, finalise `paper/video/SCRIPT-v3-draft.md` → `SCRIPT-v3.md` with
  the real report details and send it to the user; pause. When their recording arrives: extract audio, denoise
  (`afftdn`), EQ/compress, −16 LUFS; word timestamps with faster-whisper; cut to the best take per block; the
  voice sets the timing. **Presenter layout** (the face never covers the app): app window 1440 × 810 at
  (48, 48); a right column 384 px wide with the face in a 300 px circle (cream 6 px ring) and the chapter
  eyebrow; captions under the window. Two deliberate moves only: the face is large beside the title in the hook,
  shrinks into the circle as the walkthrough starts, and comes back large for the end card. It never wanders
  around the screen.
- *Synthetic voice:* Phase G as written (Chatterbox), or Gemini TTS if the user provides a key. Layout as in Phase F.

**Study numbers in the videos (user, 29 Nov):** say the totals, not "18" and "16". Checked against the data:
28 study participants (18 completed both parts); 63 live pipeline runs in the `traces` export (50 since
11 Nov; the October ones include team testing). Wording, with the brackets filled from `numbers.tex` and a fresh
`/export?table=traces` count at render time:
- "Around 30 people have taken part in our study so far, and visitors have run more than [50] live reports."
  (User's choice, 29 Nov: "around 30" for 28 enrolled; 31 study registrations in the events.)
- The honesty result as a proportion of those who compared both tools: "nearly nine in ten" (16 of 18 = 89%).
  **Never "16 of 28"**: that would be false.
- Findings card: "~30 study participants · 50+ live reports · ~9 in 10 who compared both tools: VistaDex was more
  honest about what it didn't know". Teaser finding card: the same, shortened.
- Not "50 visitors": traces carry no visitor id, and visitors who chose "Use without recording" are invisible
  by design, so only reports can be counted. The paper keeps the exact n (18 complete pairs of 28 enrolled).
