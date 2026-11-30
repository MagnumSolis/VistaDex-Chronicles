# Calm music bed: python music_v4.py SECONDS out.wav  (MIDI composed in code, rendered with FluidSynth + FluidR3_GM, reverb by convolution)
import sys, random, subprocess, numpy as np, soundfile as sf, mido
secs = float(sys.argv[1]); out = sys.argv[2]; random.seed(7)
BPM = 84; TPB = 480; beat = 60 / BPM; bar = 4 * beat
mid = mido.MidiFile(ticks_per_beat=TPB)
def track(ch, prog, vol):
    t = mido.MidiTrack(); mid.tracks.append(t)
    t.append(mido.MetaMessage('set_tempo', tempo=mido.bpm2tempo(BPM)))
    t.append(mido.Message('program_change', channel=ch, program=prog))
    t.append(mido.Message('control_change', channel=ch, control=7, value=vol))
    t.append(mido.Message('control_change', channel=ch, control=91, value=60))
    return t
# D major: Dmaj9, A/C#, Bm7, Gmaj7  (two bars each)
CH = [([50, 57, 61, 64, 66], 38), ([49, 57, 61, 64, 69], 37), ([47, 54, 57, 62, 66], 35), ([43, 50, 54, 59, 62], 31)]
nbars = int(secs / bar) + 2
ev = {k: [] for k in ("pad", "ep", "bass", "str")}
for b in range(nbars):
    chord, root = CH[(b // 2) % 4]; t0 = b * 4 * TPB
    sec = min(1.0, b / 4)  # fade-in of density over the first bars
    if b % 2 == 0:
        for n in chord[:4]: ev["pad"].append((t0, n + 12 if n < 55 else n, 8 * TPB, int(44 * (0.6 + 0.4 * sec))))
        ev["bass"].append((t0, root, 8 * TPB - 60, 42))
        if b >= 4: ev["str"].append((t0, chord[-1] + 12, 8 * TPB, 34))
    # electric piano: sparse arpeggio, eighths with rests
    pattern = [0, None, 2, 1, None, 3, 2, None] if b % 4 < 2 else [1, None, 3, None, 2, 4, None, 1]
    for i, p in enumerate(pattern):
        if p is None or (b < 2 and i % 2): continue
        n = chord[1:][p % 4] + 12
        ev["ep"].append((t0 + i * TPB // 2 + random.randint(-12, 12), n, TPB, random.randint(34, 48)))
for name, ch, prog, vol in (("pad", 0, 89, 80), ("ep", 1, 4, 88), ("bass", 2, 32, 70), ("str", 3, 49, 60)):
    tr = track(ch, prog, vol); msgs = []
    for (t, n, d, v) in ev[name]:
        msgs.append((max(0, t), mido.Message('note_on', channel=ch, note=n, velocity=v)))
        msgs.append((max(0, t) + d, mido.Message('note_off', channel=ch, note=n, velocity=0)))
    msgs.sort(key=lambda x: x[0]); last = 0
    for t, m in msgs: tr.append(m.copy(time=t - last)); last = t
mid.save("bed.mid")
subprocess.run(["fluidsynth", "-ni", "-g", "0.6", "-r", "48000", "-F", "bed_dry.wav", "/usr/share/sounds/sf2/FluidR3_GM.sf2", "bed.mid"], check=True, capture_output=True)
y, sr = sf.read("bed_dry.wav"); y = y[: int((secs + 4) * sr)]
# convolution reverb: 2.8 s exponentially decaying noise, slightly different per channel
n = int(2.8 * sr); tt = np.arange(n) / sr; rng = np.random.default_rng(1)
ir = np.stack([rng.standard_normal(n) * np.exp(-tt / 0.55) for _ in range(2)], 1); ir[: int(0.012 * sr)] = 0; ir /= np.abs(ir).sum(0) ** 0.5 * 4
from scipy.signal import fftconvolve
wet = np.stack([fftconvolve(y[:, c], ir[:, c])[: len(y)] for c in range(2)], 1)
mix = 0.72 * y + 0.55 * wet
fade = np.ones(len(mix)); fo = int(4 * sr); fade[-fo:] = np.linspace(1, 0, fo) ** 2; fi = int(1.5 * sr); fade[:fi] = np.linspace(0, 1, fi)
mix *= fade[:, None]; mix = mix[: int(secs * sr)]
import pyloudnorm as pyln
mix = pyln.normalize.loudness(mix, pyln.Meter(sr).integrated_loudness(mix), -20.0)
sf.write(out, np.clip(mix, -0.98, 0.98), sr); print(out, len(mix) / sr)
