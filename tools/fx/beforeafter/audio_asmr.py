# ASMR sound: stereo nail taps, soft scroll brushes and the Kokoro whisper. Usage: python3 audio_asmr.py <vo body.wav> <intro vo.wav> <out.wav> <intro s> <body s> <stretch>
import sys, numpy as np, soundfile as sf
V, IV, OUT, I, B, K = sys.argv[1], sys.argv[2], sys.argv[3], *map(float, sys.argv[4:7]); SR = 44100; N = int((I + B) * SR); o = np.zeros((N, 2)); rng = np.random.default_rng(5)
def put(s, t, g, pan=0.0):
    i = min(N, int(t * SR)); j = min(N, i + len(s)); a = (pan + 1) * np.pi / 4; o[i:j, 0] += s[:j - i] * g * np.cos(a); o[i:j, 1] += s[:j - i] * g * np.sin(a)
def lp(x, n): return np.convolve(x, np.ones(n) / n, 'same')
def nail(h=1.0):     # fingernail on glass: a tiny click, a short woody body and a hint of ring
    n = int(.09 * SR); t = np.arange(n) / SR; return rng.standard_normal(n) * np.exp(-t / .0012) * .7 + np.sin(6.2832 * 1850 * h * t) * np.exp(-t / .007) + .6 * np.sin(6.2832 * 620 * h * t) * np.exp(-t / .016)
def brush(d): n = int(d * SR); x = rng.standard_normal(n); x = lp(x, 5) - lp(x, 60); return x * np.sin(np.linspace(0, np.pi, n)) ** 1.6 * (1 + .35 * np.sin(np.linspace(0, d * 60, n)))
def pad(f, d): t = np.arange(int(d * SR)) / SR; return np.sin(6.2832 * f * t) * np.sin(np.pi * t / d) ** 2
for q, (t, p) in enumerate([(.12, -.7), (.3, -.55), (.42, -.7), (2.05, -.5), (2.2, -.7)]): put(nail(1 + .05 * (q % 3)), t, .3, p)
put(brush(1.1), I - .85, .5, .5)
for a, d, p in [(.15, 1.0, .4), (6.2, 1.1, -.4), (8, .95, .4), (9.1, .95, -.3), (10.4, .6, .2), (11.1, .6, -.2), (16.4, .7, .4), (25.1, .8, -.3)]: put(brush(d * K), I + a * K, .5, p)
for a, p in [(5.17, .5), (14.68, .5), (20.15, -.4), (20.27, -.3), (22.95, -.5), (23.12, .5), (29.75, -.4), (29.9, .4)]: put(nail(), I + a * K, .4, p)
t = 0
while t < I + B:
    for f, p in ((110, 0), (164.8, -.4), (220, .4)): put(pad(f, 9), t, .018, p)
    t += 6
for f, at in ((IV, .55), (V, I)):
    x, r = sf.read(f); x = np.interp(np.arange(0, len(x) / r, 1 / SR), np.arange(len(x)) / r, x); i = int(at * SR); x = x[:N - i]; d = 13      # a hair of delay between the ears makes the whisper feel close
    o[i:i + len(x), 0] += x; o[i + d:i + d + len(x), 1] += x[:len(o[i + d:i + d + len(x)])] * .94
o[-int(.4 * SR):] *= np.linspace(1, 0, int(.4 * SR))[:, None]; o *= .8 / np.abs(o).max(); sf.write(OUT, o, SR)
