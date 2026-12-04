# Top 5 buttons countdown Reel.
import json, os, subprocess, numpy as np, wave
FX = "/home/claude/fx"; V = f"{FX}/v4"; os.chdir(FX)
FONTS = "/home/claude/vaelolab/_build/fonts"
VO = "/home/claude/vaelolab-media/social/2026-12/vo4-top5-buttons.mp3"
SR = 44100; TOTAL = 59.6; FOOT_END = 56.3
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30"]
def sh(c): subprocess.run(c, check=True)
def render(tpl, cfg, nm, alpha=True):
    p = f"{V}/{nm}.json"; json.dump(cfg, open(p, "w"))
    o = f"out/r4-{nm}_alpha.mov" if alpha else f"out/r4-{nm}.mp4"
    if os.path.exists(o): return o
    sh(["python3", "render.py", tpl, p, f"r4-{nm}"] + (["--alpha"] if alpha else [])); return o
R = {"mag": f"{V}/raw-magnetic-button.mp4", "orb": f"{V}/raw-orbit-radio-buttons.mp4", "awk": f"{V}/raw-awkward-slider.mp4",
     "ring": f"{FX}/v3/raw-ring.mp4", "rube": f"{FX}/v2/raw-rube-goldberg-form.mp4"}
# (source, src_start, duration) pieces in final order
pieces = [("ring", 5.0, 1.3), ("orb", 2.2, 1.3), ("awk", 2.6, 1.4), ("mag", 5.6, 1.0), ("rube", 20.4, 1.85),   # intro montage 0 to 6.85
          ("mag", 0.0, 8.06),                      # #5 6.85 to 14.91
          ("ring", 4.5, 6.17), ("ring", 22.7, 2.40),  # #4 14.91 to 23.48
          ("orb", 0.0, 8.78),                      # #3 23.48 to 32.26
          ("awk", 0.0, 6.97),                      # #2 32.26 to 39.23
          ("rube", 12.37, 10.59)]                  # #1 39.23 to 49.82
files = []
for i, (k, a, d) in enumerate(pieces):
    f = f"{V}/pc{i:02d}.mp4"; files.append(f)
    if os.path.exists(f): continue
    fl = "fade=t=in:st=0:d=0.18:color=white," if i >= 5 and k != "ring" or i in (5, 6) else ""
    sc = "scale=756:1344,pad=1080:1920:162:380:color=0x133621," if k == "rube" else ""
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", R[k], "-vf", f"{sc}{fl}setsar=1", "-an", *ENC, f])
# CTA grid 49.82 to 56.3: five numbered tiles + comment prompt tile
gd = FOOT_END - 49.82
tiles = [("mag", 0.5, "5"), ("ring", 4.5, "4"), ("orb", 0.3, "3"), ("awk", 1.6, "2"), ("rube", 17.0, "1")]
crop = {"mag": (60, 690, 960, 780), "ring": (60, 620, 960, 900), "orb": (60, 690, 960, 780), "awk": (60, 690, 960, 780), "rube": (60, 420, 960, 1200)}
pos = [(30, 230), (550, 230), (30, 700), (550, 700), (30, 1170)]
if not os.path.exists(f"{V}/grid.mp4"):
    ins = []; fc = f"color=c=0x133621:s=1080x1920:r=30:d={gd}[b];"
    for i, (k, a, n) in enumerate(tiles):
        ins += ["-ss", str(a), "-t", str(gd), "-i", R[k]]
        x, y, w, h = crop[k]
        fc += f"[{i}:v]crop={w}:{h}:{x}:{y},scale=500:440:force_original_aspect_ratio=decrease,pad=500:440:(ow-iw)/2:(oh-ih)/2:color=0x133621,setpts=PTS-STARTPTS[t{i}];"
    last = "b"
    for i, (x, y) in enumerate(pos):
        fc += f"[{last}][t{i}]overlay={x}:{y}:enable='gte(t,{0.08 * i:.2f})':eof_action=repeat[g{i}];"; last = f"g{i}"
    fc += f"[{last}]fade=t=in:st=0:d=0.2:color=white[gv]"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[gv]", "-t", str(gd), "-an", *ENC, f"{V}/grid.mp4"])
files.append(f"{V}/grid.mp4")
open(f"{V}/l.txt", "w").write("".join(f"file '{f}'\n" for f in files))
sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{V}/l.txt", *ENC, f"{V}/base.mp4"])

# overlays
ovs = []
ovs.append((render("hook", {"duration": 3, "top": 120, "maxSize": 120, "logo": False, "kicker": "Website Lab countdown", "words": ["5 buttons", "customers", "want to press"]}, "hook"), 0, 4.0))
items = [("5", "The button that leans in", 6.85, 14.85, 140), ("4", "The rhythm game coupon", 14.91, 23.42, 160),
         ("3", "The moon size picker", 23.48, 32.2, 140), ("2", "The slider that sweats", 32.26, 39.17, 140),
         ("1", "The form with a cage", 39.23, 49.76, 60)]
for n, title, a, b, top in items:
    ovs.append((render("hook", {"duration": 3, "start": 0.05, "top": top, "maxSize": 230 if top > 100 else 190, "logo": False, "kicker": title, "words": [f"#{n}"]}, f"n{n}"), a, b))
# number badges + prompt on the grid (rendered as one alpha overlay)
badge_html = None
ovs.append((render("gridlabels", {"duration": gd, "pos": pos}, "gridlab"), 49.82, None))
for t in (40.6, 48.3):
    ovs.append((render("shockwave", {"duration": 1.0, "x": 540, "y": 900}, f"sw{int(t)}"), t, None))

# captions (sentence timings from silence detection)
C = [(0.0, 3.69, "5 website buttons your customers will actually want to press."), (4.01, 6.28, "And number one is ridiculous."),
     (6.85, 7.67, "Number five."), (8.19, 10.4, "A button that leans toward your cursor,"), (10.4, 12.2, "like it really wants the click."),
     (12.63, 14.25, "Perfect for Book now."), (14.91, 15.61, "Number four."), (16.04, 18.28, "A free pastry button that's a rhythm game."),
     (18.68, 20.68, "Tap on the beat and the café cheers."), (21.08, 22.92, "Miss it? You still get the pastry."),
     (23.48, 24.22, "Number three."), (24.66, 28.71, "A size picker where a little gold moon flies to whatever you choose."),
     (29.13, 31.67, "Petite, grand, generous."), (32.26, 32.96, "Number two."), (33.38, 36.65, "A spice slider that starts sweating when you push it to fire."),
     (36.88, 38.67, "It even looks away."), (39.23, 40.11, "And number one."), (40.51, 43.56, "A sign up form where Send is locked in a cage,"),
     (43.78, 46.83, "until a tiny machine rolls a ball all the way down."), (47.31, 49.25, "Finish the form, and the cage lifts!"),
     (49.82, 51.33, "Which one would you put on your site?"), (51.8, 52.59, "Comment the number."),
     (53.01, 56.31, "Grab the code free at vaelolab.com/lab,"), (56.53, 57.6, "and follow for more!")]
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Jost,70,&H00EFF3F2,&H00EFF3F2,&H00101A14,&H00101A14,1,0,0,0,100,100,0,0,1,7,0,2,90,90,170,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for i, (a, b, t) in enumerate(C):
    nb = C[i + 1][0] if i + 1 < len(C) else b + 0.5
    ass += f"Dialogue: 0,{ts(a + 0.05)},{ts(min(nb, b + 0.6))},Cap,,0,0,0,,{{\\fad(60,60)}}{t}\n"
open(f"{V}/cap.ass", "w").write(ass)

# audio: beat bed + effects
N = int(TOTAL * SR); mus = np.zeros(N); sfx = np.zeros(N); rng = np.random.default_rng(3)
def env(n, a=.002, d=.2): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def put(buf, t, s, g=1.0):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N and j > i: buf[i:j] += g * s[:j - i]
def kick():
    n = int(.35 * SR); t = np.arange(n) / SR; f = 50 + 110 * np.exp(-t / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .12)
def hat(d=.03): n = int(.08 * SR); return rng.standard_normal(n) * env(n, .0005, d) * .35
def clap(): n = int(.2 * SR); x = rng.standard_normal(n) * env(n, .001, .06); return np.convolve(x, np.ones(8) / 8, 'same') * .8
def tone(f, dur, d=.3, sq=False):
    n = int(dur * SR); t = np.arange(n) / SR; s = np.sign(np.sin(2 * np.pi * f * t)) * .5 if sq else np.sin(2 * np.pi * f * t)
    return s * env(n, .003, d)
def ding(f=1318.5): return tone(f, .6, .18) + .6 * tone(f * 1.5, .6, .14) + .3 * tone(f * 2, .6, .1)
def whoosh(dur=.45):
    n = int(dur * SR); x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(0, n, 256):
        c = k / n; m = max(1, int(14 - 12 * c)); out[k:k + 256] = np.convolve(x[k:k + 256], np.ones(m) / m, 'same')
    return out * np.sin(np.linspace(0, np.pi, n)) * .6
def riser(dur=2.0):
    n = int(dur * SR); t = np.arange(n) / SR; f = 200 * 2 ** (t / dur * 2.5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / dur) ** 2 * .25 + rng.standard_normal(n) * (t / dur) ** 3 * .15
def boing():
    n = int(.4 * SR); t = np.arange(n) / SR; f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / .2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .18)
def drip():
    n = int(.18 * SR); t = np.arange(n) / SR; f = 900 + 1400 * t / .18
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .05)
def cheer(dur=1.6):
    n = int(dur * SR); x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same') * 3
    return x * np.sin(np.linspace(0, np.pi, n)) ** .7 * .5
P = 0.5   # 120 BPM
t = 0.0; i = 0; bassn = [55, 65.4, 49, 58.3]
while t < FOOT_END:
    big = t >= 39.23
    put(mus, t, kick(), .9); put(mus, t + P / 2, hat(), .7)
    if i % 2 == 1: put(mus, t, clap(), .55)
    if big: put(mus, t + P / 4, hat(.015), .5); put(mus, t + 3 * P / 4, hat(.015), .5)
    put(mus, t, tone(bassn[(i // 4) % 4], P * .9, .22, sq=True), .2)
    if i % 8 == 0:
        for f in (220, 277.2, 329.6): put(mus, t, tone(f, P * 8, 2.0), .045)
    t += P; i += 1
for b in (6.85, 14.91, 23.48, 32.26, 39.23, 49.82):
    put(sfx, b - .3, whoosh(), .8); put(sfx, b + .05, ding(988 if b < 39 else 1318.5), .35)
for t0 in (1.0, 2.3, 3.7, 4.7): put(sfx, t0, whoosh(.3), .5)
put(sfx, 5.0, riser(1.8), .5)
for t0 in (7.9, 9.3, 10.6, 11.8): put(sfx, t0, boing(), .35)
put(sfx, 6.85 + 6.4, ding(1567.98), .3)
hits = json.load(open(f"{FX}/v3/ev-ring.json"))["hits"]
for k, rt in hits:
    if 4.5 <= rt < 10.67 and k == 'p': put(sfx, 14.91 + rt - 4.5, ding(), .3)
    if 22.7 <= rt < 25.1 and k == 'e': put(sfx, 14.91 + 6.17 + rt - 22.7, tone(220, .4, .2, sq=True), .4)
for t0 in (0.0, 2.2, 4.4, 6.6, 8.6):
    if t0 < 8.78: put(sfx, 23.48 + t0 + .1, ding(2093) * .7 + ding(1568) * .4, .28)
for t0 in np.arange(34.3, 37.5, .55): put(sfx, t0, drip(), .4)
put(sfx, 46.0, riser(2.3), .9); put(sfx, 48.3, cheer(2.0), .6); put(sfx, 48.3, ding(1760), .4)
put(sfx, FOOT_END + .3, ding(), .3)
vo_on = np.zeros(N)
for a, b, _ in C: vo_on[int(a * SR):int(min(TOTAL, b + .1) * SR)] = 1
k = int(.08 * SR); vo_on = np.convolve(vo_on, np.ones(k) / k, 'same')
mus *= (1 - .55 * vo_on)
fi = int((TOTAL - 2.5) * SR); mus[fi:] *= np.linspace(1, 0, N - fi)
def wav(p, x):
    x = np.clip(x, -1, 1); w = wave.open(p, 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
wav(f"{V}/bed.wav", mus * .5 + sfx * .5)

# composite
END = "out/endcard-v2.mp4"
cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{V}/base.mp4"]
fc = ""; cur = "0:v"
for k, (f, st, en) in enumerate(ovs):
    cmd += ["-itsoffset", str(st), "-i", f]
    flt = f"[{k + 1}:v]"
    if en is not None:
        flt += f"tpad=stop_mode=clone:stop_duration={max(0, en - st - 3) + 0.4},fade=t=out:st={en - 0.2}:d=0.2:alpha=1,"
    fc += f"{flt}setpts=PTS[o{k}];[{cur}][o{k}]overlay=0:0:eof_action=pass[v{k}];"; cur = f"v{k}"
ne = len(ovs) + 1
cmd += ["-i", END, "-i", f"{V}/bed.wav", "-i", VO]
fc += f"[{cur}]trim=0:{FOOT_END},setpts=PTS-STARTPTS,format=yuv420p[m];"
fc += f"[{ne}:v]setsar=1,fps=30,format=yuv420p[e];[m][e]concat=n=2:v=1:a=0[vv];"
fc += f"[vv]ass={V}/cap.ass:fontsdir={FONTS},trim=0:{TOTAL}[v];"
fc += f"[{ne + 2}:a]apad=whole_dur={TOTAL},volume=1.15[vo];[{ne + 1}:a][vo]amix=inputs=2:normalize=0,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5[au]"
cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", f"{V}/reel-top5-buttons.mp4"]
sh(cmd); print("done")
