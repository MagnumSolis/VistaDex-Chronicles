# Plan v4: demo video and teaser with a human-sounding AI narrator

This plan replaces the narration branch of `paper/PLAN-v3.md` (phases F, G, H). Phases A and E are done. It is written
to be executed step by step at medium effort. Only files under `paper/video/` change; media, models and renders
stay in the scratchpad.

`S=/tmp/claude-0/-home-user-VistaDex-Chronicles/54f391fd-19b9-5393-b8c3-5f5e22d7d52e/scratchpad`. Work in `S/v4/`.

## Goal (the user's words, 30 Nov 2026)

Both videos will be shown on the presentation day, before the team talks about the project. So:

- **No face and no recording by the user.** The narrator is an AI voice that sounds human: male, warm, calm, confident.
- **It looks like a very good product demo:** well edited, high resolution, a few tasteful transitions, nothing
  overdone.
- Demo 2:30–2:50 (rubric: 2–3 min). Teaser 30 s. Both 16:9, 1920 × 1080.

## What is already in place

| Asset | Where |
|---|---|
| The live report (MinuteMate, live run of 42 s, 0 telemetry posts) | `S/v3/rec/run1/state.json`, URL in `report-url.txt`, summary in `S/v3/report.json` |
| Real-time screencast: Welcome → form typing → Run → progress → report | `S/v3/rec/run1/frames/` (1600 × 900, 3,162 frames) + `log.json` (click times and positions) |
| Stills and y-grid scroll frames for every shot (1280 × 720 CSS px, dsf 2) | `S/v3/shots/NN-name/` + `meta.json` (element boxes) |
| Capture scripts | `S/v3/live_run.cjs`, `S/v3/capture.cjs` |
| Final words | `paper/video/SCRIPT-v3.md` (about 400 words; teaser lines T1–T4) |
| References (cloned) | `S/refs/product-launch-video/` (EveryInc workflow), `S/refs/skills/skills/` (official Remotion skills) |

The report stays in the saved browser state, so recapturing shots costs **no** live run.

## Environment facts (checked 30 Nov)

- No GPU; 4 CPU cores, 15 GB RAM, 60 GB disk. Every model below runs on CPU (slow but fine in the background).
- Reachable: Hugging Face, PyPI, npm, GitHub (clone), apt (`fluidsynth`, `fluid-soundfont-gm` available),
  `generativelanguage.googleapis.com`.
- Blocked: `api.elevenlabs.io`, `api.openai.com`, stock-music sites (Pixabay, Freesound).

---

## Phase V — The voice (≈ 90 min, mostly background)

**Approach: a bake-off, scored automatically, then confirmed by ear.** "Sounds human" is judged by listening, so
the user gets a short sample pack. Work does not wait for the reply: the top-scored voice is used, and swapping
it later only means re-running V4–V5 (about 20 min).

V1. **Candidates** (all male; permissive licences; no voice is cloned from a real person):

| # | Engine | Licence | Voice |
|---|---|---|---|
| 1 | Qwen3-TTS 1.7B CustomVoice | Apache-2.0 | built-in English male speakers (Ryan, Aiden) + instruction: "calm, warm, confident product-demo narrator, unhurried, smiling slightly" |
| 2 | Qwen3-TTS 1.7B VoiceDesign | Apache-2.0 | designed from a description: "male, early 30s, warm light baritone, neutral international English accent, relaxed and friendly, like a documentary narrator" |
| 3 | VibeVoice 1.5B | MIT | bundled male presets (e.g. Carter, Frank); long-form, natural breathing |
| 4 | Chatterbox (or Chatterbox Turbo) | MIT | conditioned on a 10 s clip of voice #2 (synthetic, so no real person), exaggeration 0.45–0.55, cfg 0.4 |
| 5 | Kokoro 82M | Apache-2.0 | `am_michael`, `bm_george` (fast baseline) |
| 6 | *Optional:* Gemini TTS (Pro) | Google terms | Charon / Algieba / Iapetus with a style prompt; **only if the user provides a Google AI Studio key** (`request_credential` for `generativelanguage.googleapis.com`; only the script text is sent) |

V2. **Test text:** blocks 1, 7 and 14 of the script (hook, a technical line, numbers), about 25 s.
V3. **Score each:** UTMOSv2 (predicted naturalness), WER with faster-whisper (≤ 0.05), speaking rate
(150–165 wpm), pitch variation (monotone check), clipping/artefact check. Rank. Write `S/v4/voice/bakeoff.md`.
V4. **Sample pack for the user:** the top 3 as 12 s MP3s plus a one-line table; send with SendUserFile (status normal)
and a push notification. Proceed with #1 unless the user picks another.
V5. **Full narration with the chosen voice:**
- Text prep in `paper/video/narration.json`: one entry per script block, the spoken text, plus a TTS spelling
  where needed ("Vista Dex", "Minute Mate", "fifty-one", quotes removed). The words stay those of `SCRIPT-v3.md`.
- Generate **per block** (not per sentence), so intonation runs across a paragraph; 3 takes per block; keep the take
  with the best UTMOS whose WER ≤ 0.05.
- Post: trim, 0.35–0.5 s between sentences, high-pass 70 Hz, gentle presence lift (+1.5 dB at 3–4 kHz), de-ess,
  2:1 compression, a very small room reverb (removes the "dry TTS" feel), loudness −16 LUFS, true peak ≤ −1.5 dBTP.
- **Word timestamps** with faster-whisper (`word_timestamps=True`) → `S/v4/voice/words.json`. All edit events are
  anchored to words (the explainroo idea).

Done when: every block has a take with WER ≤ 0.05, total voice 2:20–2:40, and `words.json` exists.

---

## Phase R — Recapture fixes (≈ 20 min)

R1. Fix the side-rail lag: scroll targets put the section tab about 90 px from the top (not 118), so the jump nav
highlights the section on screen. Re-run `capture.cjs` with `STEP = 4` for the scrolls that are shown (smoother).
R2. Recapture the four push-in targets at dsf 3 (the source quote, a score-breakdown row, the "Weak word overlap"
lead, "Named by one source only"), so the push-ins stay sharp.
R3. Assert zero POST `/events` again; re-check the stills contact sheet.

---

## Phase D — Design and edit in Remotion (≈ 3 h)

Setup: `S/v4/remo/` from the EveryInc scaffold (`npm i`), browser `/opt/pw-browsers/chromium-*/chrome-linux/chrome`.
Fonts from `@fontsource` (Fraunces, Instrument Sans, JetBrains Mono), loaded with the delayRender pattern. Read the
`remotion-best-practices`, `remotion-captions` and `remotion-multimedia` skills in `S/refs/skills/skills/` first.
Remotion is free for individuals and teams of up to 3 at a company; a student team qualifies.

**Frame.** 1920 × 1080, 30 fps (the timeline is in seconds, so a 60 fps final render is one flag if time allows).
Page colour #0B3B2C. The app sits in a **product window**: a charcoal (#232623) top bar 36 px high showing the
live URL `vistadex-app.pages.dev` in JetBrains Mono (this shows that the site is real), app area 1600 × 900, 20 px
radius, at (160, 24). No drop shadow; depth from tone only. The bottom band (about 120 px) holds the chapter eyebrow
and the captions.

**Storyboard** (times follow the voice; each shot starts on the first word of its block):

| # | Block | Visual | Motion |
|---|---|---|---|
| 1 | Hook | The live report shown in 3D perspective (rotateX 18°, slight rotateZ), dimmed to 35%; hook words fade up in Fraunces, 60 ms stagger | **Opening move:** on "failed?" the report rotates flat and lands in the window (≈ 1 s, spring, no overshoot). Product visible from frame 1 |
| 2 | Problem | Home page still, then one slow scroll | cut |
| 3 | Consent | Welcome notice; drawn cursor moves to "Use without recording", click ripple on "say no" | cut |
| 4 | Idea | Real-time typing of title and pitch, then jump cuts per field | crossfade 300 ms |
| 5 | Run | Real progress screen, sped up, with a small "Live run · 0:42" chip counting in JetBrains Mono | **lime block wipe** into the report |
| 6 | Summary | Summary still; lime outline draws around "We checked 4 claims against 9 independent sources" | highlight |
| 7 | Score | Click "How this was calculated"; scroll the breakdown | **push-in 1** (≤ 1.2×) on the Market row "Not enough data", on the word "guessed" |
| 8 | Claims | Scroll the claims; outline the four status tags in turn as they are named; hold on claim 3 "Unverified" | highlights only |
| 9 | Sources | Click "Show sources (4)" on claim 1 | **push-in 2** on a contradicting quote; **the longest hold of the video (≥ 5 s): the one moment only VistaDex delivers** |
| 10 | Leads | Lime wipe; leads; outline "Weak word overlap 0.21" on "weak" | push-in 3 (optional) |
| 11 | Objections | Objections, held | cut |
| 12 | Big Tech & gaps | Big Tech, then "Named by one source only: check it" | push-in 4 on "check it" |
| 13 | Reports | Reports page | crossfade |
| 14 | Findings | **Kinetic card:** "~30" study participants, "60+" live reports (count-ups), then a row of 10 figures filling 9 in lime: "~9 in 10 who compared both tools: VistaDex was more upfront about what it couldn't verify" | lime wipe in |
| 15 | Close | The window shrinks into the end card: VistaDex wordmark, "The evidence, and you decide.", the URL and a **QR code** to the live site (for the audience on the presentation day) | ease out, music swell |

**Motion rules** (calm, from v3 Phase F, kept):
- At most 4 push-ins, each ≤ 1.2×, eased over 0.8 s, held ≥ 3 s, each motivated by text that would be too small
  otherwise.
- One motion at a time: scroll, cursor or push-in, never two together. Scrolls are cubic in-out and ≤ 600 px/s,
  followed by a hold of ≥ 2 s.
- **Transitions, used sparingly:** the 3D landing (once), a lime colour-block wipe (450 ms, flat, 3 times, between
  chapters), 300 ms crossfades, and hard cuts everywhere else. No spins, whip pans, glitch effects or motion blur.
- Show, then say: the cursor reaches the control, the narrator names it, and the click lands on that word.
- Highlights: a lime outline (3 px, 14 px radius) drawn on in 400 ms; the rest dimmed to 75%.
- At most 3 small callout labels (charcoal, 6 px radius, Instrument Sans), using **real UI copy only**.
- Brand rules: Fraunces for titles and big numbers, Instrument Sans for captions, JetBrains Mono for small numbers;
  scores never coloured good/bad; no celebratory effects on "Confirmed".

**Captions:** burned in, at most 2 lines and 42 characters per line, Instrument Sans 34 px, #EEF2E2 in the bottom band,
timed from `words.json`. Also export `.srt` and a caption-free render.

**Visuals:** everything on screen is the real live UI at 2× resolution, plus cards drawn in code. No AI-generated
footage or images (Canva's video generator was considered: it would invent scenes and UI, which breaks the "real UI
only" rule and spends the user's AI limit).

## Phase M — Music and sound (≈ 40 min, in parallel with D)

M1. Music: compose a short MIDI piece in code (D major, about 84 BPM, I–V–vi–IV with suspended chords, soft
electric piano + warm string pad + a quiet low end, no drums). Render it with FluidSynth and the FluidR3 GM
soundfont (MIT; `apt-get install fluidsynth fluid-soundfont-gm`), add a large soft reverb, and fade to the timeline
length. Fallback: `music.py`.
M2. Sound effects generated in code, very quiet: a soft click for cursor clicks, an airy whoosh for the lime wipes,
a light tick on the count-ups.
M3. Mix: voice at −16 LUFS; music −28 LUFS under the voice (sidechain ducking), up to −20 on the opening and end
cards; final integrated −16 LUFS, true peak ≤ −1.5 dBTP, 48 kHz.

## Phase Q — Review and polish (≈ 60 min)

Q1. One still per scene (`npx remotion still`) → fix clipping and layout before the first full render.
Q2. Full render (H.264, CRF 16, yuv420p, `+faststart`).
Q3. The EveryInc review, done inline: 20 frames (peaks and transition frames) through four critic passes
(design/layout, text at 720p, narrative/pacing, brand), compiled into one revision list → re-render.
Q4. Automatic checks: push-ins ≤ 4 and ≤ 1.2×, no shot < 3 s, no scroll during a push-in, scroll speed ≤ 600 px/s;
`ffprobe` (1920 × 1080, 30 fps, 48 kHz); loudness; a contact sheet (1 frame/s) for the user; a grep of the script,
captions and metadata for "demo mode|mock|sample|offline|AI voice|synthetic|generated" (must find nothing).

## Phase T — Teaser (≈ 40 min)

30 s from the same assets and voice: hook (3D landing, 4 s) → the labelled claims (5 s) → the contradicted claim with
its quote (6 s) → leads to check (4 s) → findings card (6 s) → end card with URL and QR (5 s). Voice lines T1–T4.
No push-ins; text-led with music. Same captions and loudness rules.

## Deliverables

- `S/v4/out/VistaDex-demo-v4.mp4`, `VistaDex-demo-v4-clean.mp4`, `VistaDex-demo-v4.srt`
- `S/v4/out/VistaDex-teaser-v4.mp4`, `VistaDex-teaser-v4-clean.mp4`
- The voice sample pack (`S/v4/voice/samples/`) and the contact sheet
- Committed under `paper/video/`: this plan, `narration.json`, the Remotion source (`remotion/` without
  `node_modules`), the voice, music and capture scripts, and a README section that describes them technically.
  No media, no model weights.
- Send both videos with SendUserFile, then a push notification. Ask before pushing.

## Decisions (defaults apply if there is no answer)

1. **Voice engine:** local bake-off (default). Adding Gemini TTS needs a free Google AI Studio key from the user;
   ElevenLabs would need an account and a network change, so it is not planned.
2. **Captions on the presentation day:** both renders are delivered; captioned is recommended for a room.
3. **Plugins:** the Remotion and video-shotcraft plugins can be added from the directory; their content is already
   available here as cloned references, so the work does not depend on them.

## Risks

- CPU-only TTS is slow (1.7B models: a few minutes per block): run the generation in the background and work on R and D
  meanwhile.
- A model fails to install on Python 3.13: use a venv with Python 3.11 via `uv` (`uv venv -p 3.11`).
- The Remotion render is slow: render previews at 960 × 540 and only the final at full size.
