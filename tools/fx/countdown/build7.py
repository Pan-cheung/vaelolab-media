# HYBRID STYLE countdown builder (paper look, phone mockup, highlighter cards, #N/5 badge, comment box). Approved by Pan Dec 7 2026.
# Usage: python3 countdown/build7.py spec.json     clips come from rec7.py (780x1638 phone screens)
# spec: slug, dir (work folder), fonts (folder with Jost.ttf), vo, words [[start, end, caption]], raw {key: mp4}, order [k5..k1],
#   names [5 card texts, *marked* words get the highlighter], starts [5 item start times], send_from, grid_from, end,
#   montage [[key, src, start, end]], cards [[text, start, end]] (hook cards), send_card, src {key: start}, act {key: [[src time, sfx]]}, payoff (src time in #1), tiles {key: src}
import json, os, sys, subprocess, numpy as np, wave, math, pathlib
HERE = pathlib.Path(__file__).resolve().parent; FX = HERE.parent
S = json.load(open(sys.argv[1])); V = S["dir"]; SR = 44100; O = S["order"]; R = S["raw"]; W = S["words"]
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", "-r", "30"]
B = S["starts"]; END = S["end"]; TOTAL = END + 3.2
PW, PH, PX, PY, TILT = S.get("phone", [540, 1134, 540, 1040, -1.5])   # phone screen size, centre, tilt (spec "phone" overrides; a smaller phone leaves a gap above the captions)
def sh(c): subprocess.run(c, check=True)
def ren(tpl, cfg, nm, alpha=True):
    tag = f"{S['slug']}-{nm}"; o = FX / f"out/{tag}{'_alpha.mov' if alpha else '.mp4'}"; p = f"{V}/{nm}.json"; new = json.dumps(cfg)
    if o.exists() and os.path.exists(p) and open(p).read() == new: return str(o)
    open(p, "w").write(new); sh(["python3", str(FX / "render.py"), tpl, p, tag] + (["--alpha"] if alpha else [])); return str(o)
# paper background with the phone's soft shadow, and the rounded screen mask
from PIL import Image, ImageDraw, ImageFilter
bg = Image.new("RGB", (1080, 1920), "#F2F3EF"); sd = Image.new("L", (1080, 1920), 0)
ImageDraw.Draw(sd).rounded_rectangle((PX - PW // 2 - 22, PY - PH // 2 + 20, PX + PW // 2 + 22, PY + PH // 2 + 46), 86, fill=105)
sd = sd.rotate(-TILT, center=(PX, PY)).filter(ImageFilter.GaussianBlur(34)); bgp = bg.copy(); bgp.paste(Image.new("RGB", bg.size, "#101a14"), (0, 0), sd)
bgp.save(f"{V}/bgp.png"); m = Image.new("L", (PW * 2, PH * 2), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, PW * 2 - 1, PH * 2 - 1), 132, fill=255); m.resize((PW, PH)).save(f"{V}/mask.png")
phone = ren("phone", {"duration": 0.1, "x": PX, "y": PY, "w": PW, "tilt": TILT}, "phone")
sh(["ffmpeg", "-v", "error", "-y", "-i", phone, "-frames:v", "1", "-pix_fmt", "rgba", f"{V}/phone.png"])
segs = [(k, s, b - a) for k, s, a, b in S["montage"]]
for j, k in enumerate(O): segs.append((k, S["src"][k], (B[j + 1] if j < 4 else S["grid_from"]) - B[j]))
files = []
for i, (k, a, d) in enumerate(segs):
    f = f"{V}/pc{i:02d}.mp4"; files.append(f); rad = TILT * math.pi / 180
    slide = "0" if i == 0 else "'14*pow(max(0,1-t/0.25),3)'"    # the phone bumps up into place on each cut
    sh(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-r", "30", "-i", f"{V}/bgp.png", "-ss", str(a), "-i", R[k], "-loop", "1", "-r", "30", "-i", f"{V}/mask.png", "-loop", "1", "-r", "30", "-i", f"{V}/phone.png",
        "-filter_complex", f"[1:v]setpts=PTS-STARTPTS,fps=30:start_time=0,tpad=stop_mode=clone:stop_duration=4,scale={PW}:{PH}:flags=lanczos,format=rgba[s];[2:v]format=gray[m];[s][m]alphamerge,rotate={rad}:ow=rotw({rad}):oh=roth({rad}):c=none[r];"
        f"[0:v][r]overlay=x={PX}-w/2:y='{PY}-h/2+'{slide}[x];[x][3:v]overlay=0:y={slide}[o];[o]format=yuv420p,setsar=1[v]", "-map", "[v]", "-frames:v", str(round(d * 30)), "-an", *ENC, f])
# ending: five numbered phone tiles above the comment box
gd = END - S["grid_from"]; TW, TH = 168, 353; gx = [40 + i * 208 for i in range(5)]; gy = 400
gb = bg.copy(); dr = ImageDraw.Draw(gb); from PIL import ImageFont
F = ImageFont.truetype(f"{S['fonts']}/Jost.ttf", 62); F.set_variation_by_axes([800])
for i, x in enumerate(gx):
    dr.rounded_rectangle((x - 8, gy - 8, x + TW + 8, gy + TH + 8), 30, fill="#0f1512"); t = str(5 - i); dr.text((x + TW / 2, gy + TH + 62), t, font=F, fill="#133621", anchor="mm")
gb.save(f"{V}/gbg.png"); tm = Image.new("L", (TW * 4, TH * 4), 0); ImageDraw.Draw(tm).rounded_rectangle((0, 0, TW * 4 - 1, TH * 4 - 1), 88, fill=255); tm.resize((TW, TH)).save(f"{V}/tm.png")
ins = ["-loop", "1", "-r", "30", "-i", f"{V}/gbg.png"]; fc = ""; last = "0:v"
for i, k in enumerate(O): ins += ["-ss", str(S["tiles"][k]), "-i", R[k]]
for i in range(5): ins += ["-loop", "1", "-r", "30", "-i", f"{V}/tm.png"]
for i, k in enumerate(O):
    fc += f"[{i + 1}:v]setpts=PTS-STARTPTS,fps=30:start_time=0,tpad=stop_mode=clone:stop_duration={gd + 1},scale={TW}:{TH}:flags=lanczos,format=rgba[a{i}];[{i + 6}:v]format=gray[b{i}];[a{i}][b{i}]alphamerge[t{i}];[{last}][t{i}]overlay={gx[i]}:{gy}[g{i}];"; last = f"g{i}"
sh(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", fc + f"[{last}]format=yuv420p,setsar=1[v]", "-map", "[v]", "-frames:v", str(round(gd * 30)), *ENC, f"{V}/grid.mp4"]); files.append(f"{V}/grid.mp4")
open(f"{V}/l.txt", "w").write("".join(f"file '{f}'\n" for f in files)); sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{V}/l.txt", *ENC, f"{V}/base.mp4"])
ovs = []   # (file, start, end, seek into the overlay)
for i, (t, a, b) in enumerate(S["cards"]): ovs.append((ren("highlight", {"duration": 1.6, "top": 120, "text": t, "size": 88, "tilt": -1.8 if i % 2 == 0 else 1.6}, f"hk{i}"), a, b, .5 if i == 0 else .1))
for j in range(5):
    e = B[j + 1] if j < 4 else S["send_from"]
    ovs.append((ren("highlight", {"duration": 1.6, "top": 200, "text": S["names"][j], "size": 84, "tilt": -1.8 if j % 2 == 0 else 1.6}, f"nm{5 - j}"), B[j], e, .1))
    ovs.append((ren("badge", {"duration": .6, "n": 5 - j, "of": 5, "top": 64}, f"bd{5 - j}"), B[j], e, 0))
ovs.append((ren("highlight", {"duration": 1.6, "top": 120, "text": S["send_card"], "size": 80, "tilt": 1.6}, "send"), S["send_from"], S["grid_from"], 0))
ovs.append((ren("highlight", {"duration": 1.6, "top": 130, "text": "Which one *wins?*", "size": 92, "tilt": -1.8}, "wins"), S["grid_from"], END, 0))
ovs.append((ren("commentbox", {"duration": 3.6, "top": 960, "word": "LAB", "typeAt": S.get("type_at", 1.3), "big": "Comment *LAB* for all five"}, "cbox"), S["grid_from"], END, 0))
pay = B[4] + S["payoff"] - S["src"][O[4]]
ovs.append((ren("shockwave", {"duration": 1.0, "x": PX, "y": S.get("pay_y", 1080)}, "sw"), pay, pay + 1.0, 0))
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
ass = (HERE / "cap_head.ass").read_text().replace("&H00EFF3F2,&H00EFF3F2,&H00101A14,&H00101A14,1,0,0,0,100,100,0,0,1,7,0,2,90,90,170", "&H00EFF3F2,&H00EFF3F2,&H00101A14,&H00101A14,1,0,0,0,100,100,0,0,3,16,0,2,70,70,180").replace("Jost,70", "Jost Reel,80")
for i, (a, b, t) in enumerate(W):
    nb = W[i + 1][0] if i + 1 < len(W) else b + .4
    ass += f"Dialogue: 0,{ts(a)},{ts(min(nb, b + .3))},Cap,,0,0,0,,{t}\n"
# a real bold cut of Jost for the captions (libass cannot pick weights from the variable font)
from fontTools.ttLib import TTFont; from fontTools.varLib import instancer
os.makedirs(f"{V}/font", exist_ok=True); ft = instancer.instantiateVariableFont(TTFont(f"{S['fonts']}/Jost.ttf"), {"wght": 700})
for nr in ft["name"].names:
    if nr.nameID in (1, 4, 16): nr.string = "Jost Reel"
    elif nr.nameID in (2, 17): nr.string = "Bold"
    elif nr.nameID == 6: nr.string = "JostReel"
ft["OS/2"].usWeightClass = 700; ft.save(f"{V}/font/JostReel.ttf")
open(f"{V}/cap.ass", "w").write(ass)
# sound: the same synth as build6
src = (HERE / "build6.py").read_text(); N = int(TOTAL * SR); mus = np.zeros(N); sfx = np.zeros(N); rng = np.random.default_rng(7)
exec(src[src.index("def env("):src.index("P = 0.5;")])
P = .5; t = 0.; i = 0; bassn = [55, 65.4, 49, 58.3]
while t < END:
    put(mus, t, kick(), .9); put(mus, t + P / 2, hat(), .7)
    if i % 2: put(mus, t, clap(), .55)
    if t >= B[4]: put(mus, t + P / 4, hat(.015), .5); put(mus, t + 3 * P / 4, hat(.015), .5)
    put(mus, t, tone(bassn[(i // 4) % 4], P * .9, .22, sq=True), .2)
    if i % 8 == 0:
        for f in (220, 277.2, 329.6): put(mus, t, tone(f, P * 8, 2.0), .045)
    t += P; i += 1
for b in B + [S["send_from"], S["grid_from"]]: put(sfx, b - .3, whoosh(), .8); put(sfx, b + .05, ding(988 if b < B[4] else 1318.5), .35)
for _, _, a, _ in S["montage"][1:]: put(sfx, a - .15, whoosh(.3), .5)
tz = S["montage"][-1][2]; put(sfx, tz + .3, riser(B[0] - tz - .3), .5)
SFX["rip"] = (lambda: rng.standard_normal(int(.28 * SR)) * np.linspace(.3, 1, int(.28 * SR)) * .5, .6); SFX["scratch"] = (lambda: rng.standard_normal(int(.4 * SR)) * np.abs(np.sin(np.linspace(0, 9, int(.4 * SR)))) * .3, .45)
def acts(k, s0, a, b):
    for st, kind in S["act"].get(k, []):
        x = a + st - s0
        if a <= x < b: fn, g = SFX[kind]; put(sfx, x, fn(), g)
for k, s0, a, b in S["montage"]: acts(k, s0, a, b)
for j, k in enumerate(O): acts(k, S["src"][k], B[j], B[j + 1] if j < 4 else S["grid_from"])
put(sfx, pay - 1.8, riser(1.8), .9); put(sfx, pay, thud(), .9); put(sfx, pay, cheer(2.0), .6); put(sfx, pay + .05, ding(1760), .4)
for q in range(3): put(sfx, S["grid_from"] + S.get("type_at", 1.3) + q * .22, click(), .6)
put(sfx, END + .3, ding(), .3)
on = np.zeros(N)
for a, b, _ in W: on[int(a * SR):int(min(TOTAL, b + .1) * SR)] = 1
k = int(.08 * SR); cs = np.cumsum(np.concatenate([np.zeros(k), on])); on = (cs[k:] - cs[:-k]) / k
mus *= 1 - .55 * on; fi = int((TOTAL - 2.5) * SR); mus[fi:] *= np.linspace(1, 0, N - fi)
x = np.clip(mus * .5 + sfx * .5, -1, 1); w = wave.open(f"{V}/bed.wav", 'wb'); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype('<i2').tobytes()); w.close()
ec = ren("endcard", {"duration": 3.2, "cta": "Follow for more website tricks"}, "endcard", alpha=False)
cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{V}/base.mp4"]; fc = ""; cur = "0:v"
for q, (f, a, b, sk) in enumerate(ovs):
    cmd += ["-ss", str(sk), "-i", f]
    fc += f"[{q + 1}:v]tpad=stop_mode=clone:stop_duration=14,trim=0:{b - a:.3f},setpts=PTS-STARTPTS+{a}/TB[o{q}];[{cur}][o{q}]overlay=0:0:eof_action=pass:enable='between(t,{a},{b - .02:.3f})'[v{q}];"; cur = f"v{q}"
n = len(ovs) + 1; cmd += ["-i", ec, "-i", f"{V}/bed.wav", "-i", S["vo"]]
fc += f"[{cur}]trim=0:{END},setpts=PTS-STARTPTS,format=yuv420p[m];[m]ass={V}/cap.ass:fontsdir={V}/font[mc];[{n}:v]setsar=1,fps=30,format=yuv420p[e];[mc][e]concat=n=2:v=1:a=0,trim=0:{TOTAL}[v];"
fc += f"[{n + 2}:a]aresample={SR},apad=whole_dur={TOTAL},volume=1.15[vo];[{n + 1}:a][vo]amix=inputs=2:normalize=0,atrim=0:{TOTAL},loudnorm=I=-14:TP=-1.5[au]"
sh(cmd + ["-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-movflags", "+faststart", f"{V}/reel-{S['slug']}.mp4"])
print("done", TOTAL)
