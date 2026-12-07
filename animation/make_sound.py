"""Synthesise a simple ambient sound bed for the film (animation/out/soundtrack.wav).

Pure numpy: slow sine-wave chords that change with the scenes, and soft bell tones on the key events.
The author of this script (an AI) cannot hear the result; treat it as a placeholder you may replace with music.

Run:  python animation/make_sound.py
"""
from pathlib import Path
import wave

import numpy as np
from scipy.signal import fftconvolve

SR, DUR = 48000, 120.0
n = int(SR * DUR)
t = np.arange(n) / SR
rng = np.random.default_rng(2026)
mix = np.zeros((n, 2))
f_of = lambda m: 440.0 * 2 ** ((m - 69) / 12)


def env(t0, t1, attack, release):
    a = np.clip((t - t0) / attack, 0, 1); r = np.clip((t1 - t) / release, 0, 1)
    return (0.5 - 0.5 * np.cos(np.pi * a)) * (0.5 - 0.5 * np.cos(np.pi * r))


def pad(notes, t0, t1, amp=1.0, attack=3.0, release=4.0):
    """Sustained chord: three slightly detuned sines per note, slow shimmer, gentle upper harmonics."""
    e = env(t0, t1, attack, release)
    for m in notes:
        f = f_of(m); w = amp * min(1.0, (220.0 / f) ** 0.55) / len(notes)      # quieter towards the top
        for det in (-0.0016, 0.0, 0.0019):
            ph = rng.uniform(0, 2 * np.pi); lfo = 1 + 0.3 * np.sin(2 * np.pi * rng.uniform(0.05, 0.17) * t + rng.uniform(0, 6.28))
            s = np.sin(2 * np.pi * f * (1 + det) * t + ph) + 0.22 * np.sin(2 * np.pi * 2 * f * (1 + det) * t + ph * 1.3) \
                + 0.07 * np.sin(2 * np.pi * 3 * f * (1 + det) * t + ph * 0.7)
            pan = rng.uniform(0.25, 0.75)
            mix[:, 0] += w * e * lfo * s * np.cos(pan * np.pi / 2); mix[:, 1] += w * e * lfo * s * np.sin(pan * np.pi / 2)


def bell(t0, m, amp=0.2, length=3.5, pan=0.5):
    i0 = int(t0 * SR); k = min(int(length * SR), n - i0)
    if k <= 0: return
    tt = np.arange(k) / SR; f = f_of(m); s = np.zeros(k)
    for ratio, a, dec in ((1, 1, length / 2.6), (2.0, 0.35, length / 4), (3.01, 0.16, length / 6), (4.2, 0.07, length / 9)):
        s += a * np.sin(2 * np.pi * f * ratio * tt) * np.exp(-tt / dec)
    s *= np.clip(tt / 0.006, 0, 1) * amp
    mix[i0:i0 + k, 0] += s * np.cos(pan * np.pi / 2); mix[i0:i0 + k, 1] += s * np.sin(pan * np.pi / 2)


def sweep(t0, f0, f1, length, amp):
    i0 = int(t0 * SR); k = min(int(length * SR), n - i0); tt = np.arange(k) / SR
    f = f0 * (f1 / f0) ** (tt / length); ph = 2 * np.pi * np.cumsum(f) / SR
    s = amp * np.sin(ph) * np.sin(np.pi * np.clip(tt / length, 0, 1)) ** 0.7
    mix[i0:i0 + k, 0] += s; mix[i0:i0 + k, 1] += s


# ---- chords, one colour per scene (MIDI note numbers) ----
pad([38, 45, 52, 57], 0.0, 24.5, 0.9, attack=4)                        # open fifths: dust
pad([64, 69, 76], 12.0, 24.0, 0.35, attack=9, release=2)               # threads appear, tension rises
pad([38, 45, 54, 57, 64, 66, 69], 23.2, 30.5, 1.0, attack=1.2)         # space appears: warm major
pad([35, 42, 50, 54, 59, 61], 29.0, 44.5, 0.9)                         # does it feel weight?
pad([31, 38, 43, 50, 57, 59, 62], 43.0, 55.5, 0.9)                     # the search
pad([33, 40, 45, 50, 52, 57, 64], 54.0, 65.0, 0.95, attack=5, release=2)   # flattening the point
pad([38, 45, 50, 54, 57, 62, 66, 69, 76], 63.6, 71.5, 1.05, attack=0.8)    # gravity's shape
pad([34, 41, 46, 50, 53, 57], 70.0, 76.5, 0.9, attack=2.5, release=3)  # too perfect
pad([31, 38, 43, 46, 50, 55], 75.0, 82.0, 0.95, attack=2.5, release=3) # cancels or collapses
pad([29, 36, 41, 45, 48, 55, 57, 60], 80.5, 92.0, 1.0, attack=3.5, release=0.5)  # the closed wall
pad([72, 79, 84], 84.5, 91.9, 0.3, attack=3, release=0.3)              # its glow
pad([38, 45, 50, 53, 57, 64], 91.8, 104.5, 0.8, attack=1.5)            # one tile gone
pad([33, 40, 45, 48, 52, 55, 59], 103.0, 112.5, 0.85)                  # checking
pad([38, 45, 54, 57, 64, 66, 69], 111.0, 120.5, 1.0, attack=2.5, release=3)   # close

# ---- events ----
bell(23.4, 74, 0.16); bell(23.6, 81, 0.1, pan=0.7)
sweep(33.0, 95, 42, 1.3, 0.3); bell(33.4, 50, 0.16)
for k in range(1500):                                                  # the scan over 3,000 materials: faint ticks
    t0 = rng.uniform(46.7, 51.2); bell(t0, rng.choice([86, 88, 91, 93, 96]), 0.012, length=0.12, pan=rng.uniform(0.1, 0.9))
for k in range(75):                                                    # the 75 that looked promising
    t0 = rng.uniform(46.9, 51.3); bell(t0, rng.choice([74, 76, 79, 81]), 0.035, length=0.9, pan=rng.uniform(0.2, 0.8))
bell(60.4, 69, 0.1); bell(63.8, 74, 0.16); bell(63.9, 78, 0.12, pan=0.3); bell(64.0, 81, 0.1, pan=0.7)
for k in range(18):                                                    # rings leaving the touching point
    t0 = 64.2 + 0.5 * k; a = 0.06 * (1 - np.clip((t0 - 71.4) / 2.0, 0, 1)); bell(t0, 62, a, length=0.8)
sweep(77.0, 80, 33, 2.6, 0.32)                                         # collapse
bell(91.6, 88, 0.2, length=1.2); sweep(91.6, 60, 40, 0.8, 0.22)        # the first tile leaves the wall
steps = [96.3, 96.62, 96.94, 97.22, 97.5, 97.74, 97.98, 98.22, 98.46, 98.7, 98.94, 99.26, 99.66, 100.06, 100.54]
scale = [81, 79, 76, 74, 72, 69, 67, 64, 62, 60, 57, 55, 52, 50, 48]
for t0, m in zip(steps, scale): bell(t0, m, 0.09, length=1.4, pan=rng.uniform(0.3, 0.7))
bell(104.6, 69, 0.1); bell(104.8, 76, 0.07, pan=0.7)
bell(112.2, 78, 0.1); bell(112.7, 76, 0.1); bell(113.2, 74, 0.1)
bell(117.6, 74, 0.14); bell(117.8, 81, 0.08, pan=0.7)

# ---- space: a soft reverb, then level ----
k = int(3.2 * SR); tt = np.arange(k) / SR
wet = np.zeros_like(mix)
for c in range(2):
    ir = rng.standard_normal(k) * np.exp(-tt / 0.85); ir = np.convolve(ir, np.ones(24) / 24, mode="same"); ir /= np.sqrt((ir ** 2).sum())
    wet[:, c] = fftconvolve(mix[:, c], ir)[:n]
out = 0.72 * mix + 0.5 * wet
out *= (np.clip(t / 1.5, 0, 1) * np.clip((DUR - t) / 2.2, 0, 1))[:, None]
out = np.tanh(out / np.percentile(np.abs(out), 99.9) * 0.9) * 0.89
rms = 20 * np.log10(np.sqrt((out ** 2).mean())); peak = np.abs(out).max()
print(f"peak {peak:.3f}  rms {rms:.1f} dBFS")
p = Path(__file__).resolve().parent / "out"; p.mkdir(exist_ok=True)
with wave.open(str(p / "soundtrack.wav"), "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out * 32767).astype("<i2").tobytes())
print("wrote", p / "soundtrack.wav")
