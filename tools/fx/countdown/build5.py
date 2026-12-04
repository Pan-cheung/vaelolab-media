# Top 5 deal reveals countdown Reel (Dec 4 2026). Same structure as build4.py.
import json, os, subprocess, numpy as np, wave
FX = "/home/claude/fx"; V = f"{FX}/v5"; os.chdir(FX)
FONTS = "/home/claude/vaelolab/_build/fonts"
VO = f"{V}/vo.wav"            # ElevenLabs Lexi take, atempo 1.06
SR = 44100; FOOT_END = 55.06; TOTAL = FOOT_END + 3.2
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30"]
def sh(c): subprocess.run(c, check=True)
def render(tpl, cfg, nm, alpha=True):
    p = f"{V}/{nm}.json"; json.dump(cfg, open(p, "w"))
    o = f"out/r5-{nm}_alpha.mov" if alpha else f"out/r5-{nm}.mp4"
    if os.path.exists(o): return o
    sh(["python3", "render.py", tpl, p, f"r5-{nm}"] + (["--alpha"] if alpha else [])); return o
R = {"dep": f"{V}/raw-depth-tilt-card.mp4", "ana": f"{V}/raw-anamorphic-offer-card.mp4", "puz": f"{V}/raw-puzzle-unlock-button.mp4",
     "clo": f"{V}/raw-cloth-unveil-card.mp4", "cra": f"{V}/raw-pixel-crate-reveal.mp4"}
B = [6.34, 13.96, 21.43, 29.13, 38.77, 48.4]   # starts of #5..#1 and the grid
pieces = [("dep", 2.0, 0.9), ("ana", 7.1, 0.9), ("puz", 3.4, 0.9), ("clo", 4.4, 0.92),   # montage 0 to 3.62
          ("cra", 0.6, 2.72),                          # tease of #1 3.62 to 6.34
          ("dep", 0.74, B[1] - B[0]), ("ana", 0.96, B[2] - B[1]), ("puz", 0.0, B[3] - B[2]),
          ("cloHOLD", 0.0, 2.4), ("clo", 0.0, B[4] - B[3] - 2.4), ("cra", 0.0, B[5] - B[4])]
SHIFT = "scale=972:1728,pad=1080:1920:54:125:color=0x133621"   # shrink 90% so cards clear the #N titles and the captions
files = []
for i, (k, a, d) in enumerate(pieces):
    f = f"{V}/pc{i:02d}.mp4"; files.append(f)
    if os.path.exists(f): continue
    fl = "fade=t=in:st=0:d=0.18:color=white," if i in (5, 6, 7, 8, 10) else ""
    if k == "cloHOLD":   # covered card, slow push in while the voice sets it up
        sh(["ffmpeg", "-v", "error", "-y", "-i", R["clo"], "-vf", f"select=eq(n\\,2),loop=loop={int(d*30)}:size=1,setpts=N/30/TB,scale=1080*(1+0.06*t/{d}):-1:eval=frame,crop=1080:1920,{SHIFT},{fl}setsar=1",
            "-t", str(d), "-an", *ENC, f]); continue
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-t", str(d), "-i", R[k], "-vf", f"{SHIFT},{fl}setsar=1", "-an", *ENC, f])
gd = FOOT_END - B[5]
tiles = [("dep", 8.9, "5"), ("ana", 8.0, "4"), ("puz", 6.0, "3"), ("clo", 7.0, "2"), ("cra", 6.5, "1")]
crop = {"dep": (40, 560, 1000, 900), "ana": (40, 520, 1000, 1000), "puz": (40, 520, 1000, 1000), "clo": (40, 520, 1000, 1080), "cra": (40, 520, 1000, 1000)}
pos = [(30, 230), (550, 230), (30, 700), (550, 700), (30, 1170)]
if not os.path.exists(f"{V}/grid.mp4"):
    ins = []; fc = f"color=c=0x133621:s=1080x1920:r=30:d={gd}[b];"
    for i, (k, a, n) in enumerate(tiles):
        ins += ["-ss", str(a), "-i", R[k]]
        x, y, w, h = crop[k]
        fc += f"[{i}:v]crop={w}:{h}:{x}:{y},scale=500:440:force_original_aspect_ratio=decrease,pad=500:440:(ow-iw)/2:(oh-ih)/2:color=0x133621,tpad=stop_mode=clone:stop_duration={gd},setpts=PTS-STARTPTS[t{i}];"
    last = "b"
    for i, (x, y) in enumerate(pos):
        fc += f"[{last}][t{i}]overlay={x}:{y}:enable='gte(t,{0.08 * i:.2f})':eof_action=repeat[g{i}];"; last = f"g{i}"
    fc += f"[{last}]fade=t=in:st=0:d=0.2:color=white[gv]"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[gv]", "-t", str(gd), "-an", *ENC, f"{V}/grid.mp4"])
files.append(f"{V}/grid.mp4")
open(f"{V}/l.txt", "w").write("".join(f"file '{f}'\n" for f in files))
sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{V}/l.txt", *ENC, f"{V}/base.mp4"])

ovs = [(render("hook", {"duration": 3, "top": 120, "maxSize": 120, "logo": False, "kicker": "Website Lab countdown", "words": ["5 deals", "customers stop for"]}, "hook"), 0, 3.62)]
items = [("5", "The card that shows off"), ("4", "The sliced headline"), ("3", "The six piece coupon"), ("2", "The shy cloth"), ("1", "The pixel crate")]
for j, (n, title) in enumerate(items):
    ovs.append((render("hook", {"duration": 3, "start": 0.05, "top": 140, "maxSize": 230, "logo": False, "kicker": title, "words": [f"#{n}"]}, f"n{n}"), B[j], B[j + 1] - 0.06))
ovs.append((render("gridlabels", {"duration": gd, "pos": pos, "promptA": "Comment<br>LAB", "promptB": "free code for all five"}, "gridlab"), B[5], None))
ovs.append((render("shockwave", {"duration": 1.0, "x": 540, "y": 1000}, "sw44"), 44.2, None))
ovs.append((render("shockwave", {"duration": 1.0, "x": 540, "y": 1000}, "sw20"), 20.0, None))

# captions: sentence times from the ElevenLabs word timings divided by the 1.06 tempo
raw = [(0.16, 3.68, "5 website deals your customers will actually stop for."), (3.84, 6.4, "And number one is ridiculous."),
       (6.72, 8.0, "Number five."), (8.08, 10.48, "An offer card that tilts toward your thumb,"), (10.56, 12.56, "like a sourdough box showing off."),
       (12.68, 14.72, "Tap Reserve, and it's yours."), (14.8, 15.92, "Number four."), (16.0, 18.32, "The headline is cut into slices."),
       (18.4, 20.0, "Move around until they line up,"), (20.12, 22.64, "and free delivery snaps into place."), (22.72, 23.84, "Number three."),
       (23.88, 26.32, "A bike shop deal in six pieces."), (26.44, 28.64, "Swap them back, and the code drops out."), (28.68, 30.8, "15% off, earned."),
       (30.88, 32.0, "Number two."), (32.08, 34.64, "Something new is hiding under a cloth."), (34.68, 37.52, "Give it a shy tug, and it drops back down."),
       (37.6, 38.64, "Pull for real,"), (38.8, 40.88, "and hello, maple pear galette."), (41.1, 42.4, "And number one."),
       (42.56, 45.2, "Today's deal is locked in a pixel crate."), (45.28, 46.4, "Tap, tap, tap..."), (46.56, 49.28, "and boom! Free cinnamon knot."),
       (49.36, 51.2, "Send this to the café owner"), (51.28, 53.2, "whose deal hides at the bottom of the page."), (53.28, 54.4, "Which one wins?"),
       (54.6, 55.84, "Comment LAB,"), (55.88, 58.24, "and I'll send you the code for all five."), (58.36, 59.28, "Follow for more!")]
C = [(a / 1.06, b / 1.06, t) for a, b, t in raw]
json.dump(C, open(f"{V}/captions.json", "w"))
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
    ass += f"Dialogue: 0,{ts(a + 0.03)},{ts(min(nb, b + 0.5))},Cap,,0,0,0,,{{\\fad(60,60)}}{t}\n"
open(f"{V}/cap.ass", "w").write(ass)

# audio: beat bed + effects (same synth as build4)
N = int(TOTAL * SR); mus = np.zeros(N); sfx = np.zeros(N); rng = np.random.default_rng(5)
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
def thud(): n = int(.25 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(90 + 200 * np.exp(-t / .02)) / SR) * env(n, .001, .08) + rng.standard_normal(n) * env(n, .001, .03) * .4
def click(): return tone(2600, .05, .01) * .8
def cheer(dur=1.6):
    n = int(dur * SR); x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same') * 3
    return x * np.sin(np.linspace(0, np.pi, n)) ** .7 * .5
P = 0.5; t = 0.0; i = 0; bassn = [55, 65.4, 49, 58.3]
while t < FOOT_END:
    big = t >= B[4]
    put(mus, t, kick(), .9); put(mus, t + P / 2, hat(), .7)
    if i % 2 == 1: put(mus, t, clap(), .55)
    if big: put(mus, t + P / 4, hat(.015), .5); put(mus, t + 3 * P / 4, hat(.015), .5)
    put(mus, t, tone(bassn[(i // 4) % 4], P * .9, .22, sq=True), .2)
    if i % 8 == 0:
        for f in (220, 277.2, 329.6): put(mus, t, tone(f, P * 8, 2.0), .045)
    t += P; i += 1
for b in B:
    put(sfx, b - .3, whoosh(), .8); put(sfx, b + .05, ding(988 if b < B[4] else 1318.5), .35)
for t0 in (0.85, 1.75, 2.65): put(sfx, t0, whoosh(.3), .5)
put(sfx, 3.7, thud(), .5); put(sfx, 4.9, thud(), .5); put(sfx, 4.4, riser(1.9), .5)
for t0 in (7.4, 8.6, 9.8, 11.0): put(sfx, t0, boing(), .3)
put(sfx, 12.5, ding(1567.98), .35)
for t0 in (15.4, 16.8, 18.2): put(sfx, t0, whoosh(.35), .35)
put(sfx, 20.0, ding(2093) * .7 + ding(1568) * .4, .4)
for t0 in (22.1, 22.55, 23.35, 23.8, 24.6, 25.05): put(sfx, t0, click(), .6)
put(sfx, 25.4, ding(1760), .4)
put(sfx, 32.9, whoosh(.5), .5); put(sfx, 33.8, boing(), .45); put(sfx, 35.0, riser(1.4), .5); put(sfx, 36.5, cheer(1.4), .4); put(sfx, 36.6, ding(1568), .35)
for t0 in (39.67, 41.27, 42.77): put(sfx, t0, thud(), .7)
put(sfx, 42.4, riser(1.8), .9); put(sfx, 44.2, thud(), .9); put(sfx, 44.2, cheer(2.0), .6); put(sfx, 44.25, ding(1760), .4)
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
        "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", f"{V}/reel-top5-deals.mp4"]
sh(cmd); print("done")
