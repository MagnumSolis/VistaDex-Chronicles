# Chatterbox narration, one line at a time, each line checked by speech recognition and regenerated if it drifts.
import json, sys, os, re, time, numpy as np, soundfile as sf, torch
os.environ.setdefault("HF_HUB_DISABLE_XET", "1"); torch.set_num_threads(os.cpu_count())
from chatterbox.tts import ChatterboxTTS
from faster_whisper import WhisperModel
import jiwer, librosa
D = sys.argv[1]; EX = float(sys.argv[2]) if len(sys.argv) > 2 else 0.55; CFG = float(sys.argv[3]) if len(sys.argv) > 3 else 0.4
PROMPT = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != "-" else None
cfg = json.load(open(f"{D}/script.json")); os.makedirs(f"{D}/vo", exist_ok=True); os.makedirs(f"{D}/vo/lines", exist_ok=True)
tts = ChatterboxTTS.from_pretrained(device="cpu"); asr = WhisperModel("small.en", device="cpu", compute_type="int8")
norm = lambda s: re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("vistadex", "vista dex").replace("’", "'")).split()
def clean_wer(ref, hyp):
    r, h = " ".join(norm(ref)), " ".join(norm(hyp)); return jiwer.wer(r, h) if r else 0
rng = np.random.default_rng(11); out = {}; SR = tts.sr
for sc in cfg["scenes"]:
    if not sc["lines"]: continue
    parts, lines, t = [], [], 0.0
    for li, ln in enumerate(sc["lines"]):
        best = None
        for attempt in range(4):
            torch.manual_seed(100 * attempt + li)
            w = tts.generate(ln.replace("VistaDex", "Vista Dex"), exaggeration=EX, cfg_weight=CFG, **({"audio_prompt_path": PROMPT} if PROMPT else {})).squeeze(0).numpy()
            idx = np.where(np.abs(w) > 0.012)[0]; w = w[max(0, idx[0] - int(0.04 * SR)): idx[-1] + int(0.12 * SR)]
            segs, _ = asr.transcribe(librosa.resample(w.astype(np.float32), orig_sr=SR, target_sr=16000), beam_size=5, language="en"); hyp = " ".join(s.text for s in segs)
            e = clean_wer(ln, hyp)
            if best is None or e < best[0]: best = (e, w, hyp)
            if e <= 0.08: break
        e, w, hyp = best; print(f"{sc['id']}[{li}] wer {e:.2f} tries {attempt + 1} | {hyp.strip()[:90]}", flush=True)
        sf.write(f"{D}/vo/lines/{sc['id']}_{li}.wav", w, SR)
        lines.append({"text": ln, "start": t, "end": t + len(w) / SR, "wer": e})
        gap = 0.38 + 0.12 * rng.random(); parts += [w, np.zeros(int(gap * SR), np.float32)]; t += len(w) / SR + gap
    audio = np.concatenate(parts).astype(np.float32); sf.write(f"{D}/vo/{sc['id']}.wav", audio, SR)
    out[sc["id"]] = {"dur": len(audio) / SR, "lines": lines}
json.dump(out, open(f"{D}/vo/timing.json", "w"), indent=1); print("total", round(sum(v["dur"] for v in out.values()), 1))
