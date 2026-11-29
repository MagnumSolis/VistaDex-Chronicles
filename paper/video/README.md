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
