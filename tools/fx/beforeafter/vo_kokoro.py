# Whisper style narration with Kokoro (Apache 2.0), each line fitted to its caption slot. Usage: python3 vo_kokoro.py <model dir> <out.wav> [voice]
import sys, numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
D, OUT = sys.argv[1], sys.argv[2]; V = sys.argv[3] if len(sys.argv) > 3 else 'af_nicole'
L = [(.08, 3.5, "It's three forty. Your customer wants to know one thing."), (3.6, 4.55, "Are you open?"), (4.63, 6.1, "She closes the pop up."), (6.17, 7.9, "Scrolls past the welcome."), (7.96, 9.1, "Past your story."),
 (9.18, 11.2, "Still no hours, so she leaves."), (11.3, 13.6, "Here's the same site, with four fixes."), (13.7, 15.65, "One. Lose the pop up."), (15.76, 18.95, "Two. Say what you sell and where, in one line."), (19.02, 21.8, "Three. Put today's hours right at the top."),
 (21.88, 25.1, "Four. Make Call and Directions the biggest buttons."), (25.2, 27.2, "Same photo, same bakery."), (27.3, 29.6, "Now the answer is on the first screen."), (29.7, 33.0, "Save this, then open your own site, on your phone.")]
K = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0   # stretch of the whole Reel
L = [(a * K, b * K, t) for a, b, t in L]
k = Kokoro(D + '/kokoro-v1.0.onnx', D + '/voices-v1.0.bin'); SR = 24000; o = np.zeros(int(33.2 * K * SR))
def trim(a): i = np.where(np.abs(a) > .008)[0]; return a[max(0, i[0] - 240):i[-1] + 1200]
for s, e, t in L:
    sp = .95
    for _ in range(8):
        a = trim(k.create(t, voice=V, speed=sp, lang='en-us')[0]); d = len(a) / SR
        if d <= e - s - .03: break
        sp = min(2.0, sp * d / (e - s - .05))
    a = a / (np.sqrt(np.mean(a ** 2)) + 1e-9) * .09; i = int(s * SR); a = a[:len(o) - i]; o[i:i + len(a)] += a; print(f'{sp:.2f} {d:.2f}/{e - s:.2f} {t}')
sf.write(OUT, np.clip(o, -1, 1), SR)
