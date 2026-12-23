# Usage: python3 build.py <out.mp4> [--stills t,t,...]   photos hero.jpg, shop.jpg, story.jpg must be in WORK
import os, sys, subprocess, pathlib, json, wave, numpy as np, shutil
from playwright.sync_api import sync_playwright
H = pathlib.Path(__file__).resolve().parent; FX = H.parent; WORK = pathlib.Path('/tmp/w'); K = float(os.environ.get('STRETCH', 1)); D = 33.2 * K; SR = 44100
html = (H / 'page.html').read_text().replace('FX/', FX.as_uri() + '/'); (WORK / 'ba.html').write_text(html)
logo = (FX / 'templates/logo-dark-animated.svg').read_text(); out = sys.argv[1]
st = [float(x) for x in sys.argv[3].split(',')] if '--stills' in sys.argv else None
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1080, 'height': 1920})
    pg.on('pageerror', lambda e: print('ERR', e)); pg.add_init_script('window.LOGO=' + json.dumps(logo)); pg.goto((WORK / 'ba.html').as_uri()); pg.wait_for_timeout(500)
    if st:
        for i, t in enumerate(st): pg.evaluate('t=>seek(t)', t); pg.screenshot(path=f'/tmp/w/st{i:02d}.jpg', type='jpeg', quality=88)
        b.close(); sys.exit()
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '/tmp/w/ba-v.mp4'], stdin=subprocess.PIPE)
    for i in range(round(D * 30)): pg.evaluate('t=>seek(t)', i / 30 / K); ff.stdin.write(pg.screenshot(type='jpeg', quality=95))
    ff.stdin.close(); ff.wait(); b.close()
# sound: quiet electric piano chords and soft interface sounds
N = int(D * SR); m = np.zeros(N); f = np.zeros(N); rng = np.random.default_rng(3)
def put(B, t, s, g): i = min(N, int(t * SR)); j = min(N, i + len(s)); B[i:j] += g * s[:j - i]
def ep(fr, d=2.4): t = np.arange(int(d * SR)) / SR; return (np.sin(6.2832 * fr * t) + .35 * np.sin(12.566 * fr * t) * np.exp(-t / .25)) * np.minimum(1, t / .008) * np.exp(-t / .9)
def tap(): t = np.arange(int(.05 * SR)) / SR; return np.sin(6.2832 * 1500 * t) * np.exp(-t / .006) + rng.standard_normal(len(t)) * np.exp(-t / .003) * .4
def pop(): t = np.arange(int(.14 * SR)) / SR; return np.sin(6.2832 * np.cumsum(420 + 500 * t / .14) / SR) * np.exp(-t / .04)
def swish(): n = int(.3 * SR); x = np.convolve(rng.standard_normal(n), np.ones(10) / 10, 'same'); return x * np.sin(np.linspace(0, np.pi, n)) ** 2
ch = [(220, 261.6, 329.6, 392), (174.6, 220, 261.6, 329.6), (261.6, 329.6, 392, 493.9), (196, 246.9, 293.7, 392)]
t = 0; i = 0
while t < D:
    for j, n in enumerate(ch[i % 4]): put(m, t + j * .012, ep(n), .16); put(m, t + 1.5, ep(n, 1.2), .07)
    put(m, t, ep(ch[i % 4][0] / 2), .22)
    for q in range(4): put(m, t + q * .6 + .3, tap(), .05)
    t += 2.4; i += 1
for a, s, g in [(.15, swish, .3), (2.05, pop, .5), (5.17, tap, .6), (6.2, swish, .35), (8, swish, .35), (9.1, swish, .35), (10.4, swish, .6), (11.1, swish, .5), (14.68, tap, .7), (14.8, pop, .35), (16.5, swish, .35), (20.15, pop, .5), (22.95, pop, .5), (25.1, swish, .5)]: put(f, a * K, s(), g)
vo = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', os.environ.get('VO', str(H.parents[2] / 'social/2026-12/vo-sample-before-after.mp3')), '-f', 's16le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True).stdout, '<i2') / 32768
v = np.zeros(N); v[:min(N, len(vo))] = vo[:N]; m[-SR:] *= np.linspace(1, 0, SR); x = np.clip(m * float(os.environ.get('MUSIC', .3)) + f * .3 + v, -1, 1) * .8
w = wave.open('/tmp/w/ba.wav', 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/w/ba-v.mp4', '-i', '/tmp/w/ba.wav', '-c:v', 'copy', '-af', 'loudnorm=I=-14:TP=-1.5', '-ar', '44100', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True); print('done')
