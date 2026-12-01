# Score TTS candidates: python score.py REF.txt a.wav b.wav ...  -> bake/scores.json + table
import sys, json, re, numpy as np, soundfile as sf, librosa, jiwer
from faster_whisper import WhisperModel
ref = open(sys.argv[1]).read(); files = sys.argv[2:]
norm = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("vista dex", "vistadex").replace("minute mate", "minutemate")).split()
asr = WhisperModel("small.en", device="cpu", compute_type="int8")
try:
    import utmosv2; mos_model = utmosv2.create_model(pretrained=True)
except Exception as e:
    print("no UTMOSv2:", e); mos_model = None
rows = []
for f in files:
    y, sr = sf.read(f); y = y if y.ndim == 1 else y.mean(1); dur = len(y) / sr
    segs, _ = asr.transcribe(f, word_timestamps=True, language="en")
    words = [w for s in segs for w in s.words]; hyp = " ".join(w.word for w in words)
    wer = jiwer.wer(" ".join(norm(ref)), " ".join(norm(hyp)))
    speech = sum(w.end - w.start for w in words); wpm = len(words) / dur * 60
    y16 = librosa.resample(y.astype(np.float32), orig_sr=sr, target_sr=16000)
    f0 = librosa.yin(y16, fmin=60, fmax=300, sr=16000); rms = librosa.feature.rms(y=y16, frame_length=2048, hop_length=512)[0]
    n = min(len(f0), len(rms)); voiced = f0[:n][rms[:n] > np.percentile(rms, 40)]
    st = 12 * np.log2(voiced / np.median(voiced)); pitch_sd = float(np.std(st[(st > -12) & (st < 12)]))
    mos = None
    if mos_model is not None:
        try: mos = float(mos_model.predict(input_path=f, device="cpu"))
        except Exception as e: print("mos fail", f, e)
    rows.append(dict(file=f, dur=round(dur, 1), wpm=round(wpm), wer=round(wer, 3), pitch_sd_semitones=round(pitch_sd, 2), utmos=None if mos is None else round(mos, 3), peak=round(float(np.abs(y).max()), 3)))
    print(rows[-1], flush=True)
json.dump(rows, open("bake/scores.json", "w"), indent=1)
rows.sort(key=lambda r: -(r["utmos"] or 0))
print("\n| file | UTMOS | WER | wpm | pitch SD | dur |\n|---|---|---|---|---|---|")
for r in rows: print(f"| {r['file'].split('/')[-1]} | {r['utmos']} | {r['wer']} | {r['wpm']} | {r['pitch_sd_semitones']} | {r['dur']} |")
