#!/usr/bin/env python3
"""Voice a 20s stereo master: cinematic orchestral-pulse music + SFX + VO mix.

Layers
  MUSIC  warm detuned-string pad, low drone, soft sub pulse, riser->impact,
         resolved final chord.
  SFX    whoosh into the organizing line, boom at the DISCIPLINE reveal,
         gentle swell into the brand, soft final pulse.
  VO     deep male lines placed on the scene timeline.
"""
import os, math, json, wave
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
VO_DIR = os.path.join(ROOT, 'vo')
SR = 44100
DUR = 20.0
N = int(SR * DUR)
t = np.arange(N) / SR

rng = np.random.default_rng(7)

# ---------------------------------------------------------------- timeline
# (label, start_s) — must fit within DUR
VO_TIMELINE = [('a', 0.50), ('b', 5.00), ('c', 10.20),
               ('d', 13.90), ('e', 17.70)]

def load_vo(label):
    p = os.path.join(VO_DIR, f'vo_{label}.wav')
    with wave.open(p, 'rb') as w:
        sr = w.getframerate()
        data = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return data.astype(np.float32) / 32768.0, sr


def place(samples, start, sr=SR):
    out = np.zeros(N, np.float32)
    i0 = int(start * sr)
    i1 = min(N, i0 + len(samples))
    out[i0:i1] += samples[:i1 - i0]
    return out


def add_sig(buf, sig, t0, t1=None):
    """Add signal into buf across [t0, t1] (or t0+len/sr). Trim/pad to fit."""
    if t1 is None:
        t1 = t0 + len(sig) / SR
    i0 = int(t0 * SR)
    i1 = int(t1 * SR)
    n = min(len(sig), i1 - i0, N - i0)
    if n <= 0:
        return buf
    buf[i0:i0 + n] += sig[:n]
    return buf


def env_adsr(n, a, d, s, r, s_level=0.7):
    e = np.zeros(n)
    a_n, d_n, r_n = int(a * SR), int(d * SR), int(r * SR)
    s_n = max(0, n - a_n - d_n - r_n)
    e[:a_n] = np.linspace(0, 1, a_n)
    if d_n:
        e[a_n:a_n + d_n] = np.linspace(1, s_level, d_n)
    if s_n:
        e[a_n + d_n:a_n + d_n + s_n] = s_level
    if r_n:
        tail = np.linspace(s_level, 0, r_n)
        e[-r_n:] = tail[:r_n]
    return e


def sine(freq, dur, sr=SR):
    return np.sin(2 * np.pi * freq * np.arange(int(dur * sr)) / sr)


def lowpass(x, cutoff):
    """Cheap one-pole lowpass."""
    rc = 1.0 / (2 * np.pi * cutoff)
    dt = 1.0 / SR
    alpha = dt / (rc + dt)
    out = np.empty_like(x)
    acc = 0.0
    for i, v in enumerate(x):
        acc += alpha * (v - acc)
        out[i] = acc
    return out


# ================================================================ MUSIC
music = np.zeros(N)

# warm detuned string pad (D2/A2/D3/F3 stack with slow chorus)
pad_freqs = [73.42, 110.0, 146.83, 174.61, 220.0]
pad_phase = 0.0
for i, f in enumerate(pad_freqs):
    det = 1.0 + (i % 3 - 1) * 0.0015
    seg = np.sin(2 * np.pi * f * det * t + pad_phase)
    # add a harmonic for warmth
    seg += 0.35 * np.sin(2 * np.pi * f * 2 * t + 0.7)
    seg *= 0.9 + 0.12 * np.sin(2 * np.pi * 0.12 * t + i)
    music += seg * 0.16

# low drone (root octave)
drone = np.sin(2 * np.pi * 36.71 * t) + 0.5 * np.sin(2 * np.pi * 55.0 * t + 1.0)
music += drone * 0.22

# soft sub pulse (72 bpm -> beat 0.833s) starting at 4.6s
beat = 60.0 / 72.0
for b in np.arange(4.6, DUR, beat):
    i0 = int(b * SR)
    n = int(0.45 * SR)
    if i0 + n > N:
        break
    seg = sine(55.0, 0.45)
    seg *= env_adsr(n, 0.004, 0.3, 0.0, 0.15, s_level=0.2)
    # accent every 4th beat a touch harder
    if int(round((b - 4.6) / beat)) % 4 == 0:
        seg *= 1.4
    add_sig(music, seg * 0.35, b)

# riser into the reveal (8.6 -> 10.4)
riser = rng.standard_normal(int((10.4 - 8.6) * SR))
riser_env = np.linspace(0.0, 1.0, len(riser)) ** 2.2
riser_f = 200 + 900 * np.linspace(0, 1, len(riser)) / 44100
riser = lowpass(riser, 400) * riser_env
add_sig(music, riser * 0.5, 8.6, 10.4)

# resolved chord entering the brand (13.0 -> sustained)
for f, g in [(146.83, 0.16), (174.61, 0.14), (220.0, 0.16), (293.66, 0.10)]:
    i0 = int(13.0 * SR)
    seg = np.sin(2 * np.pi * f * (t[i0:] - 13.0))
    seg *= env_adsr(N - i0, 1.2, 0.0, 0.0, 6.0, s_level=1.0)
    add_sig(music, seg * g, 13.0)

# ================================================================ SFX
sfx = np.zeros(N)

# whoosh into the organizing line (4.6 -> 5.4)
whoosh = rng.standard_normal(int(0.8 * SR))
whoosh_env = np.sin(np.linspace(0, np.pi, len(whoosh))) ** 2
whoosh = lowpass(whoosh, 1500) * whoosh_env
add_sig(sfx, whoosh * 0.8, 4.6, 5.4)

# boom + sparkle at the reveal (10.4)
boom = sine(45.0, 0.9)
boom *= env_adsr(int(0.9 * SR), 0.004, 0.5, 0.0, 0.4, s_level=0.4)
add_sig(sfx, boom * 0.9, 10.4)
# metallic shimmer
for delay, g in [(0.03, 0.10), (0.09, 0.07), (0.18, 0.05)]:
    st = int((10.4 + delay) * SR)
    n = int(1.2 * SR)
    shim = sine(1100.0, 1.2) + 0.6 * sine(1650.0, 1.2)
    shim *= env_adsr(n, 0.003, 0.2, 0.0, 0.9, s_level=0.3)
    add_sig(sfx, shim * g, 10.4 + delay)

# gentle swell into the brand (13.0 -> 13.9)
swell = rng.standard_normal(int(0.9 * SR))
swell_env = np.linspace(0, 1, len(swell)) ** 1.5
swell = lowpass(swell, 900) * swell_env
add_sig(sfx, swell * 0.45, 13.0, 13.9)

# soft final pulse at closing (16.6)
fin = sine(73.42, 0.7)
fin *= env_adsr(int(0.7 * SR), 0.01, 0.4, 0.0, 0.3, s_level=0.35)
add_sig(sfx, fin * 0.5, 16.6)

# ================================================================ VO
vo = np.zeros(N)
for label, start in VO_TIMELINE:
    samples, sr0 = load_vo(label)
    # resample if needed (should already be 44.1k)
    if sr0 != SR:
        x = np.arange(len(samples)) * sr0 / SR
        samples = np.interp(x, np.arange(len(samples)), samples).astype(np.float32)
    vo += place(samples, start)

# fade out at the very end
fade = int(0.8 * SR)
vo[-fade:] *= np.linspace(1, 0, fade)
music[-fade:] *= np.linspace(1, 0, fade)
sfx[-fade:] *= np.linspace(1, 0, fade)

# ---------------------------------------------------------------- mix
master = music * 0.52 + sfx * 0.9 + vo * 0.85
# gentle master limiter-ish soft clip
master = np.tanh(master * 1.1)

# normalize to -1 dBFS peak
peak = np.max(np.abs(master))
master = master / max(peak, 1e-9) * 0.891

stereo = np.stack([master, master], axis=1)
with wave.open(os.path.join(ROOT, 'master.wav'), 'wb') as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(SR)
    w.writeframes((stereo * 32767).astype(np.int16).tobytes())
print('wrote master.wav', master.shape)
