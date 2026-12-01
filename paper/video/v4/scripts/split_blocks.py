# Split chunk audio into blocks using word timestamps; check WER per block.
# python split_blocks.py TAG  -> full/TAG/blocks/<id>.wav + full/TAG/words.json
import sys, json, re, os, numpy as np, soundfile as sf, jiwer
from faster_whisper import WhisperModel
tag = sys.argv[1]; chunks = json.load(open("full/chunks.json"))
B = {b["id"]: b for b in json.load(open("/home/user/VistaDex-Chronicles/paper/video/narration.json"))["blocks"]}
norm = lambda s: re.sub(r"[^a-z0-9' ]", " ", s.lower().replace("vistadex", "vista dex").replace("minutemate", "minute mate")).split()
m = WhisperModel("small.en", device="cpu", compute_type="int8")
os.makedirs(f"full/{tag}/blocks", exist_ok=True); out = {}
for c, ids in chunks.items():
    f = f"full/{tag}-{c}.wav"
    if not os.path.exists(f): print("missing", f); continue
    y, sr = sf.read(f)
    segs, _ = m.transcribe(f, word_timestamps=True, language="en", initial_prompt="Vista Dex, Minute Mate, Scribbl.")
    W = [(w.word.strip(), w.start, w.end) for s in segs for w in s.words]
    # assign words to blocks by cumulative reference word counts (robust to small ASR differences via alignment on block-first words)
    refs = [norm(B[i]["tts"]) for i in ids]; hyp = [norm(w[0]) for w in W]
    flat = []; [flat.extend([(k, x) for x in h]) for k, h in enumerate(hyp)]
    bounds = [0]; pos = 0
    for r in refs[:-1]:
        target = pos + len(r); best, bi = 1e9, target
        for j in range(max(0, target - 6), min(len(W), target + 7)):  # find word index whose start follows the largest gap near target
            gap = W[j][1] - W[j - 1][2] if j > 0 else 0
            score = abs(j - target) - 4 * gap
            if score < best: best, bi = score, j
        bounds.append(bi); pos = bi
    bounds.append(len(W))
    for k, i in enumerate(ids):
        ws = W[bounds[k]:bounds[k + 1]]
        t0 = max(0, ws[0][1] - 0.12); t1 = min(len(y) / sr, ws[-1][2] + 0.25)
        clip = y[int(t0 * sr):int(t1 * sr)]
        fade = int(0.01 * sr); clip[:fade] *= np.linspace(0, 1, fade); clip[-fade:] *= np.linspace(1, 0, fade)
        sf.write(f"full/{tag}/blocks/{i}.wav", clip, sr)
        wer = jiwer.wer(" ".join(norm(B[i]["tts"])), " ".join(norm(" ".join(w[0] for w in ws))))
        out[i] = {"dur": round(len(clip) / sr, 3), "wer": round(wer, 3), "words": [{"w": w[0], "t0": round(w[1] - t0, 3), "t1": round(w[2] - t0, 3)} for w in ws]}
        print(i, out[i]["dur"], "WER", out[i]["wer"], "|", " ".join(w[0] for w in ws)[:110])
json.dump(out, open(f"full/{tag}/words.json", "w"), indent=1)
