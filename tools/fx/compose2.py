# Long Reel composer: raw demo + kinetic labels + progress ring + shockwaves + zoom through + grid split + notifications + captions + VO + end card.
# Usage: python3 compose2.py plan.json
import json, os, subprocess, sys, re
FX = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("FONTS", "/home/claude/vaelolab/_build/fonts")
P = json.load(open(sys.argv[1]))
name, raw, vo = P["name"], P["raw"], P["vo"]
work = f"{FX}/v2/work-{name}"; os.makedirs(work, exist_ok=True)
END = f"{FX}/out/endcard-v2.mp4"

def sh(cmd): subprocess.run(cmd, check=True)
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())
def render(tpl, cfg, nm):
    cp = f"{work}/{nm}.json"; json.dump(cfg, open(cp, "w"))
    sh(["python3", f"{FX}/render.py", tpl, cp, f"{name}-{nm}", "--alpha"])
    return f"{FX}/out/{name}-{nm}_alpha.mov"

D = dur(raw)
Tz, Tg = P["zoom_at"], P["grid_end"]
ENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "30"]
# 1. pieces
sh(["ffmpeg", "-v", "error", "-y", "-i", raw, "-t", str(Tz - 0.6), "-an", *ENC, f"{work}/p1.mp4"])
zsrc = P.get("zoom_src", Tz - 0.6)
sh(["ffmpeg", "-v", "error", "-y", "-ss", str(zsrc), "-t", "0.6", "-i", raw, "-vf",
    "zoompan=z='1+pow(on/18,2.2)*5':x='iw/2-(iw/zoom/2)':y='ih*0.52-(ih/zoom/2)':d=1:s=1080x1920:fps=30,"
    "gblur=sigma='2':steps=1,fade=t=out:st=0.42:d=0.18:color=white", "-frames:v", "18", "-an", *ENC, f"{work}/p2.mp4"])
gd = Tg - Tz
cells = P["grid_src"]
inputs = []
for o in cells: inputs += ["-ss", str(o), "-t", str(gd), "-i", raw]
order = [4, 1, 3, 5, 7, 0, 2, 6, 8]   # centre first, then outwards
fc = f"color=c=0x101a14:s=1080x1920:r=30:d={gd}[b0];"
for i in range(9): fc += f"[{i}:v]scale=352:626,setpts=PTS-STARTPTS[c{i}];"
last = "b0"
for k, i in enumerate(order):
    x, y = 6 + (i % 3) * 358, 6 + (i // 3) * 636
    fc += f"[{last}][c{i}]overlay={x}:{y}:enable='gte(t,{0.05 + k * 0.06:.2f})':eof_action=repeat[g{k}];"; last = f"g{k}"
fc += f"[{last}]fade=t=in:st=0:d=0.25:color=white[gv]"
sh(["ffmpeg", "-v", "error", "-y", *inputs, "-filter_complex", fc, "-map", "[gv]", "-t", str(gd), "-an", *ENC, f"{work}/p3.mp4"])
sh(["ffmpeg", "-v", "error", "-y", "-ss", str(Tg), "-i", raw, "-an", *ENC, f"{work}/p4.mp4"])
open(f"{work}/l.txt", "w").write("".join(f"file 'p{i}.mp4'\n" for i in (1, 2, 3, 4)))
sh(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{work}/l.txt", *ENC, f"{work}/base.mp4"])
BD = dur(f"{work}/base.mp4")

# 2. overlays (alpha MOVs placed at times)
ovs = []   # (file, start, end or None, fade_out)
h = P["hook"]
f = render("hook", {"duration": 3, "top": h.get("top", 190), "maxSize": h.get("maxSize", 150), "logo": False, "kicker": h["kicker"], "words": h["words"]}, "hook")
ovs.append((f, 0, h["until"], True))
for k, lab in enumerate(P.get("labels", [])):
    f = render("hook", {"duration": 3, "start": 0.05, "top": lab.get("top", 190), "maxSize": lab.get("maxSize", 140), "logo": False, "kicker": lab["kicker"], "words": lab["words"]}, f"lab{k}")
    ovs.append((f, lab["start"], lab["end"], True))
if "progress" in P:
    pr = P["progress"]; T = pr["end"] - pr["start"]
    f = render("progress", {"duration": T, "x": pr.get("x", 790), "y": pr.get("y", 110), "label": pr["label"], "steps": [[t - pr["start"], p] for t, p in pr["steps"]]}, "progress")
    ovs.append((f, pr["start"], pr["end"], True))
for k, t in enumerate(P.get("shock", [])):
    f = render("shockwave", {"duration": 1.0, "x": 540, "y": P.get("shock_y", 1000)}, f"sw{k}")
    ovs.append((f, t, None, False))
if "notifs" in P:
    n = P["notifs"]; T = n["end"] - n["start"]
    f = render("notifs", {"duration": T, "top": n.get("top", 220), "app": n["app"], "items": n["items"]}, "notifs")
    ovs.append((f, n["start"], n["end"], True))

# 3. captions
W0 = json.load(open(P["words"])); W = []
i = 0
while i < len(W0):
    t = [x["text"].lower().strip(".!,") for x in W0[i:i+5]]
    if t == ["vaelolab", "dot", "com", "slash", "lab"]:
        W.append({"text": "vaelolab.com/lab" + ("." if W0[i+4]["text"].endswith(".") else ""), "start": W0[i]["start"], "end": W0[i+4]["end"]}); i += 5
    else:
        W.append(W0[i]); i += 1
txt_fix = [(r"vaelolab dot com slash lab", "vaelolab.com/lab")]
chunks, cur = [], []
for w in W:
    cur.append(w)
    t = w["text"]
    if t[-1] in ".!?" or (t[-1] in ",:" and len(cur) >= 6) or len(cur) >= 10:
        chunks.append(cur); cur = []
if cur: chunks.append(cur)
def ts(t): return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"
VD = 0.1
ev = []
for i, c in enumerate(chunks):
    a = c[0]["start"] + VD if i else 0
    b = (chunks[i + 1][0]["start"] + VD) if i + 1 < len(chunks) else c[-1]["end"] + VD + 0.3
    s = " ".join(x["text"] for x in c)
    for a1, b1 in txt_fix: s = re.sub(a1, b1, s)
    ev.append((a, b, s))
mv = P.get("caption_mv", 300)
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Jost,64,&H00EFF3F2,&H00EFF3F2,&H00141A10,&H00141A10,1,0,0,0,100,100,0,0,3,18,0,2,90,90,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{t}\n" for a, b, t in ev)
open(f"{work}/cap.ass", "w").write(ass)

# 4. assemble
total = BD + dur(END)
cmd = ["ffmpeg", "-v", "error", "-y", "-i", f"{work}/base.mp4"]
fc = ""; cur = "0:v"
for k, (f, st, en, fo) in enumerate(ovs):
    cmd += ["-itsoffset", str(st), "-i", f]
    flt = f"[{k + 1}:v]"
    if en is not None:
        hold = max(0.0, en - st - 3.0)
        flt += f"tpad=stop_mode=clone:stop_duration={hold + 0.5},"
        if fo: flt += f"fade=t=out:st={en - 0.3}:d=0.3:alpha=1,"
    fc += f"{flt}setpts=PTS[o{k}];[{cur}][o{k}]overlay=0:0:eof_action=pass[v{k}];"; cur = f"v{k}"
fc += f"[{cur}]ass={work}/cap.ass:fontsdir={FONTS},trim=0:{BD},setpts=PTS-STARTPTS,format=yuv420p[m];"
ne = len(ovs) + 1
cmd += ["-i", END, "-i", vo]
fc += f"[{ne}:v]setsar=1,fps=30,format=yuv420p[e];[m][e]concat=n=2:v=1:a=0[v];"
fc += f"[{ne + 1}:a]adelay=100|100,apad=whole_dur={total},atrim=0:{total}[au]"
cmd += ["-filter_complex", fc, "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", P["out"]]
sh(cmd)
print("ok", P["out"], round(total, 2), "base", round(BD, 2))
