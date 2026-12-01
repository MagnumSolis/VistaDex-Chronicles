# Procedural music bed (royalty-free by construction): warm pad + soft arpeggio + gentle pulse, with reverb.
import numpy as np, soundfile as sf, sys
from scipy import signal
dur = float(sys.argv[1]); out = sys.argv[2]; energy = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
SR = 44100; bpm = 76; beat = 60 / bpm; bar = 4 * beat
n = int(dur * SR) + SR * 4; t = np.arange(n) / SR
mid = lambda m: 440 * 2 ** ((m - 69) / 12)
prog = [[50, 57, 62, 66, 69, 76], [47, 54, 62, 66, 69, 73], [43, 50, 59, 62, 66, 71], [45, 52, 57, 61, 64, 71]]  # Dmaj9, Bm9, Gmaj9, A6/9
L = np.zeros(n); R = np.zeros(n); rng = np.random.default_rng(7)
def env_ad(length, a, d):
    e = np.ones(length); ai = int(a * SR); e[:ai] = np.linspace(0, 1, ai); di = int(d * SR); e[-di:] *= np.linspace(1, 0, di); return e
chord_len = 2 * bar; nch = int(np.ceil(dur / chord_len)) + 1
for k in range(nch):
    ch = prog[k % 4]; s0 = int(k * chord_len * SR); ln = int((chord_len + 1.5) * SR); s1 = min(n, s0 + ln); ln = s1 - s0
    if ln <= 0: break
    tt = np.arange(ln) / SR; e = env_ad(ln, 1.2, 1.8)
    for i, m in enumerate(ch):
        f = mid(m); amp = 0.06 if i else 0.08
        for det, side in [(-0.12, L), (0.12, R)]:
            ph = 2 * np.pi * f * (1 + det / 100) * tt
            w = np.sin(ph) + 0.35 * np.sin(2 * ph + 0.3) + 0.12 * np.sin(3 * ph)
            side[s0:s1] += amp * e * w * (0.85 + 0.15 * np.sin(2 * np.pi * 0.11 * tt + i))
    # arpeggio on eighth notes, upper chord tones
    notes = ch[2:] + [ch[3] + 12]
    for q in range(int(chord_len / (beat / 2))):
        if rng.random() < 0.18: continue
        m = notes[(q * 2 + (q // 4)) % len(notes)] + 12; f = mid(m)
        a0 = s0 + int(q * beat / 2 * SR); ln2 = int(1.6 * SR); a1 = min(n, a0 + ln2)
        if a1 <= a0: continue
        tt2 = np.arange(a1 - a0) / SR; tone = np.sin(2 * np.pi * f * tt2) * np.exp(-tt2 * 3.2) * (0.035 + 0.01 * rng.random())
        pan = 0.5 + 0.35 * np.sin(q); L[a0:a1] += tone * (1 - pan); R[a0:a1] += tone * pan
    if energy > 0:  # soft pulse: low sine "kick" on beats 1 and 3, and shaker on off-beats
        for q in range(8):
            a0 = s0 + int(q * beat * SR)
            if q % 2 == 0:
                ln3 = int(0.35 * SR); a1 = min(n, a0 + ln3); tt3 = np.arange(a1 - a0) / SR
                kick = np.sin(2 * np.pi * (55 + 60 * np.exp(-tt3 * 30)) * tt3) * np.exp(-tt3 * 9) * 0.22 * energy
                L[a0:a1] += kick; R[a0:a1] += kick
            b0 = a0 + int(beat / 2 * SR); ln4 = int(0.08 * SR); b1 = min(n, b0 + ln4)
            if b1 > b0:
                hs = rng.normal(0, 1, b1 - b0) * np.exp(-np.arange(b1 - b0) / SR * 60) * 0.025 * energy
                L[b0:b1] += hs; R[b0:b1] += hs * 0.8
bl, al = signal.butter(2, 5200 / (SR / 2), "low"); L = signal.lfilter(bl, al, L); R = signal.lfilter(bl, al, R)
bh, ah = signal.butter(1, 70 / (SR / 2), "high"); L = signal.lfilter(bh, ah, L); R = signal.lfilter(bh, ah, R)
ir_t = np.arange(int(2.6 * SR)) / SR; irL = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 2.4); irR = rng.normal(0, 1, len(ir_t)) * np.exp(-ir_t * 2.4)
irL /= np.sqrt((irL ** 2).sum()); irR /= np.sqrt((irR ** 2).sum())
wl = signal.fftconvolve(L, irL)[:n]; wr = signal.fftconvolve(R, irR)[:n]
L = 0.72 * L + 0.45 * wl; R = 0.72 * R + 0.45 * wr
x = np.stack([L, R], 1)[: int(dur * SR)]
fade_in, fade_out = int(1.5 * SR), int(3 * SR); x[:fade_in] *= np.linspace(0, 1, fade_in)[:, None]; x[-fade_out:] *= np.linspace(1, 0, fade_out)[:, None]
x /= np.abs(x).max() / 0.8; sf.write(out, x.astype(np.float32), SR); print("music", out, round(dur, 1), "s")
