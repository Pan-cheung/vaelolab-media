# Short single idea Reel builder: base clip + caption card overlay + voice + music and effects made in code.
# Usage: python3 build.py spec.json
# spec: slug, out, dur, base (1080x1920 mp4) or panel {src, cuts: [[start, end]]}, vo, caps [{text, start, end}], follow, press, followTop, followH, sfx [[t, name, gain]], bells (true for the winter bed)
import json, sys, subprocess, pathlib, wave, os, math, numpy as np
from playwright.sync_api import sync_playwright
HERE = pathlib.Path(__file__).resolve().parent; FX = HERE.parent
S = json.load(open(sys.argv[1])); D = S['dur']; W = f"/tmp/short-{S['slug']}"; os.makedirs(W, exist_ok=True); SR = 44100
def sh(c): subprocess.run(c, check=True)
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-r", "30"]
if 'panel' in S:      # component clip from rec_bare.py (1000x1250) as one big rounded card
    P = S['panel']; X, Y, PW, PH = 40, P.get('top', 400), 1000, 1250
    from PIL import Image, ImageDraw, ImageFilter
    bg = Image.new("RGB", (1080, 1920), P.get('bg', "#133621")); sd = Image.new("L", (1080, 1920), 0)
    ImageDraw.Draw(sd).rounded_rectangle((X, Y + 24, X + PW, Y + PH + 30), 48, fill=120); sd = sd.filter(ImageFilter.GaussianBlur(30))
    bg.paste(Image.new("RGB", bg.size, "#06140b"), (0, 0), sd); bg.save(f"{W}/bg.png")
    m = Image.new("L", (PW * 2, PH * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW * 2 - 1, PH * 2 - 1), 96, fill=255); m.resize((PW, PH)).save(f"{W}/mask.png")
    n = len(P['cuts']); fc = f"[1:v]fps=30,split={n}" + "".join(f"[s{i}]" for i in range(n)) + ";"
    for i, (a, b) in enumerate(P['cuts']): fc += f"[s{i}]trim={a}:{b},setpts=PTS-STARTPTS[p{i}];"
    fc += "".join(f"[p{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0,tpad=stop_mode=clone:stop_duration=20,format=rgba[s];[2:v]format=gray[m];[s][m]alphamerge[r];[0:v][r]overlay={X}:{Y},format=yuv420p,setsar=1[v]"
    S['base'] = f"{W}/base.mp4"
    sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-r", "30", "-i", f"{W}/bg.png", "-i", P['src'], "-loop", "1", "-r", "30", "-i", f"{W}/mask.png", "-filter_complex", fc, "-map", "[v]", "-t", str(D), *ENC, "-crf", "15", S['base']])
# overlay frames
N = round(D * 30); logo = (FX / "templates/logo-dark-animated.svg").read_text()
ov = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", "30", "-c:v", "png", "-i", "-", "-c:v", "qtrle", f"{W}/ov.mov"], stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"]); pg = b.new_page(viewport={"width": 1080, "height": 1920})
    pg.on("pageerror", lambda e: sys.exit("page error " + str(e)))
    pg.add_init_script(f"window.CFG={json.dumps(S)};window.LOGO={json.dumps(logo)};"); pg.goto((HERE / "overlay.html").as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(300)
    for i in range(N): pg.evaluate("t=>window.seek(t)", i / 30); ov.stdin.write(pg.screenshot(omit_background=True))
    b.close()
ov.stdin.close(); ov.wait()
# sound
src = (FX / "countdown/build6.py").read_text(); N = int(D * SR); mus = np.zeros(N); fx = np.zeros(N); rng = np.random.default_rng(7)
exec(src[src.index("def env("):src.index("P = 0.5;")])
def bell(f, g=1.0): return g * (tone(f, 1.2, .35) + .5 * tone(f * 2.76, 1.2, .12) + .25 * tone(f * 5.4, 1.2, .05))
def jingle(): x = rng.standard_normal(int(.12 * SR)); return np.diff(x, prepend=0) * env(len(x), .001, .03) * .5
def wind(d_=1.6): n = int(d_ * SR); x = np.convolve(rng.standard_normal(n), np.ones(24) / 24, 'same') * 3; return x * np.sin(np.linspace(0, np.pi, n)) ** 1.5 * .6
def crack(): n = int(.3 * SR); return rng.standard_normal(n) * env(n, .0005, .02) + .5 * tone(3100, .3, .03)
def gulp(): n = int(.28 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(420 * np.exp(-t / .09) + 90) / SR) * env(n, .004, .09)
def shine(): return sum(np.pad(ding(f), (i * 3087, (3 - i) * 3087)) for i, f in enumerate((1318, 1568, 2093, 2637))) * .5
SFX = {"wind": wind, "whoosh": whoosh, "ding": ding, "click": click, "thud": thud, "boing": boing, "crack": crack, "gulp": gulp, "shine": shine, "riser": lambda: riser(1.2), "cheer": lambda: cheer(1.4)}
t, i = 0.0, 0; bass = [65.4, 55, 87.3, 98]
if S.get('bells'):    # an original little winter pattern, C Am F G
    ch = [(523, 659, 784), (440, 523, 659), (349 * 2, 440 * 2, 523), (392 * 2, 494, 587)]
    while t < D:
        b_ = (i // 8) % 4; put(mus, t, bell(ch[b_][[0, 2, 1, 2, 0, 1, 2, 1][i % 8]] * (2 if i % 8 in (1, 5) else 1)), .22)
        put(mus, t, jingle(), .3 if i % 2 else .16)
        if i % 2 == 0: put(mus, t, kick(), .6)
        if i % 4 == 0: put(mus, t, tone(bass[b_] * 2, .9, .4), .3)
        t += .25; i += 1
else:
    while t < D:
        put(mus, t, kick(), .9); put(mus, t + .25, hat(), .7)
        if i % 2: put(mus, t, clap(), .55)
        put(mus, t, tone(bass[(i // 4) % 4], .45, .22, sq=True), .2)
        if i % 8 == 0:
            for f in (220, 277.2, 329.6): put(mus, t, tone(f, 4, 2.0), .045)
        t += .5; i += 1
for a, k, g in S['sfx'] + [[S['follow'] - .1, 'whoosh', .6], [S['press'], 'click', .9], [S['press'] + .1, 'ding', .35]]: put(fx, a, SFX[k](), g)
raw = subprocess.run(["ffmpeg", "-v", "error", "-i", S['vo'], "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
vo = np.zeros(N); r = np.frombuffer(raw, '<i2') / 32768; r = r[:N]; vo[:len(r)] = r
e = np.convolve(np.abs(vo), np.ones(4410) / 4410, 'same'); duck = 1 - .6 * np.minimum(1, e / .03)
fo = int(.25 * SR); mix = mus * .42 * duck + fx * .5 + vo * 1.25; mix[-fo:] *= np.linspace(1, .3, fo)
w = wave.open(f"{W}/mix.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(mix * .7, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
sh(["ffmpeg", "-v", "error", "-y", "-i", S['base'], "-i", f"{W}/ov.mov", "-i", f"{W}/mix.wav", "-filter_complex", "[0:v][1:v]overlay=0:0,format=yuv420p[v];[2:a]loudnorm=I=-14:TP=-1.5,aresample=44100[a]", "-map", "[v]", "-map", "[a]", "-t", str(D), *ENC, "-crf", "18", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", S['out']])
print("done", S['out'])
