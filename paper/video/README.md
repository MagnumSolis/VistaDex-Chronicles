# Demo and teaser videos

Scripts that made `VistaDex-demo-v2.mp4` (2:32) and `VistaDex-teaser.mp4` (0:29). Media files are not committed.

| Step | Script | Notes |
|---|---|---|
| Narration | `tts_cb.py <dir> 0.55 0.4` | Chatterbox TTS (MIT), one line at a time; each line is checked with faster-whisper and regenerated if it drifts from `script.json`. Needs a venv with `chatterbox-tts faster-whisper jiwer "setuptools<81"`, and `HF_HUB_DISABLE_XET=1`. |
| Screen recording | `record.mjs <dir>` | Dev server on :5173. Key-free mock path; the live Worker is blocked, so nothing is sent or recorded. 1.5x pixels via CSS zoom; logs a camera focus event at every point and click. Each scene waits for its narration. |
| Edit | `compose.py <dir> out.mp4` | Smoothed auto-zoom camera, captions, chapter labels, animated title and findings cards, crossfades. `CLEAN=1` renders without captions (used for the teaser montage). |
| Music and mix | `mix.py <dir> video.mp4 final.mp4 -17 0.35` | `music.py` generates the bed in code (no licensing issues); voice EQ and compression; music ducks under the voice; -15 LUFS. |
| Teaser | `teaser/teaser.py` | Cards and three montage shots from the clean demo render. |

`<dir>` must also contain `fonts/` (TTF copies of Fraunces, Instrument Sans and JetBrains Mono from web/node_modules/@fontsource).
The scripts use absolute paths from the session that made them (the web/ checkout and node_modules); adjust them before running elsewhere.

To use your own voice and face instead of the AI narration, see `FACECAM-GUIDE.md`.

## v4 (narrated demo and teaser for the presentation day)

Plan: `PLAN-video-v4.md`. Words: `SCRIPT-v3.md` / `narration.json`. Sources in `v4/` (no media, no keys).

| Step | Script | Notes |
|---|---|---|
| Live run | `v4/scripts/live_run.cjs` | One live screening on vistadex-app.pages.dev, CDP screencast; "Use without recording"; asserts zero POST /events. |
| Shots | `v4/scripts/capture4.cjs` | Stills and y-grid scroll frames (4 CSS px steps) from the saved report, 1280 × 720 at dsf 2; element boxes in `meta.json`. |
| Narration | `v4/scripts/gemini_tts.py`, `split_blocks.py` | Gemini TTS (3.1 Flash TTS, voice Charon) in 6 requests; split into blocks and checked with faster-whisper word timestamps (WER per block). The API key is read from a file outside the repo. |
| Timeline | `v4/scripts/build_timeline.py`, `build_teaser.py`, `qa.py` | Every cut, click, highlight and push-in is anchored to the word that names it; checks the motion rules. |
| Edit | `v4/remotion/` | Remotion 4 composition driven by the timeline JSON: product window with the live URL, 3D opening, lime wipes, highlights, drawn cursor, captions, findings and end cards (QR code). Assets are served from a local HTTP server on :8090. |
| Sound | `v4/scripts/music_v4.py`, `mix_v4.py` | MIDI composed in code, rendered with FluidSynth + FluidR3_GM (MIT); generated click and whoosh; ducking; −16 LUFS, true peak ≤ −1.5 dBTP. |
