# Generic countdown Reel builder (same look and sound as build4/build5), driven by a spec JSON.
# Usage: python3 countdown/build6.py spec.json
# spec: slug, vo (wav), words (list of [start, end, text] in vo time), raw {key: mp4}, order [k5,k4,k3,k2,k1],
#       kickers [5 strings], hook [words], montage [[key, src],...4], tease_src, src {key: start}, act {key: [src times of action sfx]},
#       payoff {key: src time of the end state}, tiles {key: src}, grid_from (time the grid starts), end (time end card starts)
import json, os, sys, subprocess, numpy as np, wave
S = json.load(open(sys.argv[1])); FX = "/home/claude/fx"; os.chdir(FX); V = f"{FX}/{S['dir']}"
FONTS = "/home/claude/vaelolab/_build/fonts"; SR = 44100
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", "30"]
SHIFT = "scale=972:1728,pad=1080:1920:54:125:color=0x133621"
def sh(c): subprocess.run(c, check=True)
def render(tpl, cfg, nm, alpha=True):
    p = f"{V}/{nm}.json"; json.dump(cfg, open(p, "w")); tag = f"{S['slug']}-{nm}"
    o = f"out/{tag}_alpha.mov"
    if os.path.exists(o): return o
    sh(["python3", "render.py", tpl, p, tag, "--alpha"]); return o
W = S["words"]; O = S["order"]; R = S["raw"]
def dur(k): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", R[k]]))
B = list(S["starts"]) + [S["grid_from"]]; FOOT_END = S["end"]; TOTAL = FOOT_END + 3.2
mont_end = B[0] - S.get("tease", 2.6); per = mont_end / 4
pieces = [(k, s, per) for k, s in S["montage"]] + [(O[4], S["tease_src"], B[0] - mont_end)]
for j, k in enumerate(O): pieces.append((k, S["src"][k], B[j + 1] - B[j]))
files = []
for i, (k, a, d) in enumerate(pieces):
    f = f"{V}/pc{i:02d}.mp4"; files.append(f)
    if os.path.exists(f): continue
    fl = "fade=t=in:st=0:d=0.18:color=white," if i >= 4 else ""
    hold = max(0, a + d - dur(k) + 0.1)
    sh(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-i", R[k], "-vf", f"tpad=stop_mode=clone:stop_duration={hold:.2f},{SHIFT},{fl}setsar=1", "-t", str(d), "-an", *ENC, f])
gd = FOOT_END - B[5]
pos = [(30, 230), (550, 230), (30, 700), (550, 700), (30, 1170)]
if not os.path.exists(f"{V}/grid.mp4"):
    ins = []; fc = f"color=c=0x133621:s=1080x1920:r=30:d={gd}[b];"
    for i, k in enumerate(O):
        ins += ["-ss", str(S["tiles"][k]), "-i", R[k]]
        fc += f"[{i}:v]crop=1000:1000:40:520,scale=500:440:force_original_aspect_ratio=decrease,pad=500:440:(ow-iw)/2:(oh-ih)/2:color=0x133621,tpad=stop_mode=clone:stop_duration={gd},setpts=PTS-STARTPTS[t{i}];"
    last = "b"
    for i, (x, y) in enumerate(pos):
        fc += f"[{last}][t{i}]overlay={x}:{y}:enable='gte(t,{0.08 * i:.2f})':eof_action=repeat[g{i}];"; last = f"g{i}"
    fc += f"[{last}]fade=t=in:st=0:d=0.2:color=white[gv]"
    sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc, "-map", "[gv]", "-t", str(gd), "-an", *ENC, f"{V}/grid.mp4"])
files.append(f"{V}/grid.mp4")
open(f"{V}/l.txt", "w").write("".join(f"file '{f}'\n" for f in files))
sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{V}/l.txt", *ENC, f"{V}/base.mp4"])
ovs = [(render("hook", {"duration": 3, "top": 120, "maxSize": 120, "logo": False, "kicker": "Website Lab countdown", "words": S["hook"]}, "hook"), 0, mont_end)]
for j in range(5):
    ovs.append((render("hook", {"duration": 3, "start": 0.05, "top": 140, "maxSize": 230, "logo": False, "kicker": S["kickers"][j], "words": [f"#{5 - j}"]}, f"n{5 - j}"), B[j], B[j + 1] - 0.06))
ovs.append((render("gridlabels", {"duration": gd, "pos": pos, "promptA": "Comment<br>LAB", "promptB": "free code for all five"}, "gridlab"), B[5], None))
pay = B[4] + S["payoff"][O[4]] - S["src"][O[4]]
ovs.append((render("shockwave", {"duration": 1.0, "x": 540, "y": 1000}, "sw"), pay, None))
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ass = open(f"{FX}/countdown/cap_head.ass").read()
for i, (a, b, t) in enumerate(W):
    nb = W[i + 1][0] if i + 1 < len(W) else b + 0.5
    ass += f"Dialogue: 0,{ts(a + 0.03)},{ts(min(nb, b + 0.5))},Cap,,0,0,0,,{{\\fad(60,60)}}{t}\n"
open(f"{V}/cap.ass", "w").write(ass)
N = int(TOTAL * SR); mus = np.zeros(N); sfx = np.zeros(N); rng = np.random.default_rng(7)
def env(n, a=.002, d=.2): t = np.arange(n) / SR; return np.minimum(1, t / a) * np.exp(-t / d)
def put(buf, t, s, g=1.0):
    i = int(t * SR); j = min(N, i + len(s))
    if 0 <= i < N and j > i: buf[i:j] += g * s[:j - i]
def kick():
    n = int(.35 * SR); t = np.arange(n) / SR; f = 50 + 110 * np.exp(-t / .03)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .001, .12)
def hat(d=.03): n = int(.08 * SR); return rng.standard_normal(n) * env(n, .0005, d) * .35
def clap(): n = int(.2 * SR); x = rng.standard_normal(n) * env(n, .001, .06); return np.convolve(x, np.ones(8) / 8, 'same') * .8
def tone(f, d_, d=.3, sq=False):
    n = int(d_ * SR); t = np.arange(n) / SR; s = np.sign(np.sin(2 * np.pi * f * t)) * .5 if sq else np.sin(2 * np.pi * f * t)
    return s * env(n, .003, d)
def ding(f=1318.5): return tone(f, .6, .18) + .6 * tone(f * 1.5, .6, .14) + .3 * tone(f * 2, .6, .1)
def whoosh(d_=.45):
    n = int(d_ * SR); x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(0, n, 256):
        c = k / n; m = max(1, int(14 - 12 * c)); out[k:k + 256] = np.convolve(x[k:k + 256], np.ones(m) / m, 'same')
    return out * np.sin(np.linspace(0, np.pi, n)) * .6
def riser(d_=2.0):
    n = int(d_ * SR); t = np.arange(n) / SR; f = 200 * 2 ** (t / d_ * 2.5)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * (t / d_) ** 2 * .25 + rng.standard_normal(n) * (t / d_) ** 3 * .15
def boing():
    n = int(.4 * SR); t = np.arange(n) / SR; f = 180 + 120 * np.sin(2 * np.pi * 9 * t) * np.exp(-t / .2)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * env(n, .002, .18)
def thud(): n = int(.25 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(90 + 200 * np.exp(-t / .02)) / SR) * env(n, .001, .08) + rng.standard_normal(n) * env(n, .001, .03) * .4
def click(): return tone(2600, .05, .01) * .8
def cheer(d_=1.6):
    n = int(d_ * SR); x = np.convolve(rng.standard_normal(n), np.ones(30) / 30, 'same') * 3
    return x * np.sin(np.linspace(0, np.pi, n)) ** .7 * .5
SFX = {"boing": (boing, .35), "click": (click, .6), "thud": (thud, .6), "whoosh": (lambda: whoosh(.35), .4), "ding": (lambda: ding(1568), .35), "chime": (lambda: ding(2093) * .7 + ding(1568) * .4, .4)}
P = 0.5; t = 0.0; i = 0; bassn = [55, 65.4, 49, 58.3]
while t < FOOT_END:
    put(mus, t, kick(), .9); put(mus, t + P / 2, hat(), .7)
    if i % 2 == 1: put(mus, t, clap(), .55)
    if t >= B[4]: put(mus, t + P / 4, hat(.015), .5); put(mus, t + 3 * P / 4, hat(.015), .5)
    put(mus, t, tone(bassn[(i // 4) % 4], P * .9, .22, sq=True), .2)
    if i % 8 == 0:
        for f in (220, 277.2, 329.6): put(mus, t, tone(f, P * 8, 2.0), .045)
    t += P; i += 1
for b in B:
    put(sfx, b - .3, whoosh(), .8); put(sfx, b + .05, ding(988 if b < B[4] else 1318.5), .35)
for q in range(1, 4): put(sfx, per * q - .15, whoosh(.3), .5)
put(sfx, mont_end + .4, riser(B[0] - mont_end - .3), .5)
for j, k in enumerate(O):
    for st, kind in S["act"][k]:
        tt = B[j] + st - S["src"][k]
        if B[j] <= tt < B[j + 1]: fn, g = SFX[kind]; put(sfx, tt, fn(), g)
put(sfx, pay - 1.8, riser(1.8), .9); put(sfx, pay, thud(), .9); put(sfx, pay, cheer(2.0), .6); put(sfx, pay + .05, ding(1760), .4)
put(sfx, FOOT_END + .3, ding(), .3)
vo_on = np.zeros(N)
for a, b, _ in W: vo_on[int(a * SR):int(min(TOTAL, b + .1) * SR)] = 1
k = int(.08 * SR); vo_on = np.convolve(vo_on, np.ones(k) / k, 'same')
mus *= (1 - .55 * vo_on)
fi = int((TOTAL - 2.5) * SR); mus[fi:] *= np.linspace(1, 0, N - fi)
x = np.clip(mus * .5 + sfx * .5, -1, 1); w = wave.open(f"{V}/bed.wav", 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{V}/base.mp4"]; fc = ""; cur = "0:v"
for k, (f, st, en) in enumerate(ovs):
    cmd += ["-itsoffset", str(st), "-i", f]; flt = f"[{k + 1}:v]"
    if en is not None: flt += f"tpad=stop_mode=clone:stop_duration={max(0, en - st - 3) + 0.4},fade=t=out:st={en - 0.2}:d=0.2:alpha=1,"
    fc += f"{flt}setpts=PTS[o{k}];[{cur}][o{k}]overlay=0:0:eof_action=pass[v{k}];"; cur = f"v{k}"
ne = len(ovs) + 1
cmd += ["-i", "out/endcard-v2.mp4", "-i", f"{V}/bed.wav", "-i", S["vo"]]
fc += f"[{cur}]trim=0:{FOOT_END},setpts=PTS-STARTPTS,format=yuv420p[m];[{ne}:v]setsar=1,fps=30,format=yuv420p[e];[m][e]concat=n=2:v=1:a=0[vv];"
fc += f"[vv]ass={V}/cap.ass:fontsdir={FONTS},trim=0:{TOTAL}[v];"
fc += f"[{ne + 2}:a]apad=whole_dur={TOTAL},volume=1.15[vo];[{ne + 1}:a][vo]amix=inputs=2:normalize=0,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5[au]"
cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", f"{V}/reel-{S['slug']}.mp4"]
sh(cmd); print("done", TOTAL)
