# Compose a Lab Reel: raw demo + kinetic hook overlay (held) + sentence captions + VO + fx end card.
# Usage: python3 compose.py <name> <raw.mp4> <hook_alpha.mov> <vo.mp3> <words.json> <out.mp4> [marginV] [tail_caption]
import json, subprocess, sys
name, raw, hook, vo, words, out = sys.argv[1:7]
mv = int(sys.argv[7]) if len(sys.argv) > 7 else 260
tail = sys.argv[8] if len(sys.argv) > 8 else "Free code at vaelolab.com/lab"
import os
FX = os.path.dirname(os.path.abspath(__file__))
FONTS = os.environ.get("FONTS", "/home/claude/vaelolab/_build/fonts")
os.makedirs(f"{FX}/reels", exist_ok=True)
END = f"{FX}/out/endcard-reels.mp4"
VO_DELAY = 0.10
CAP = int(os.environ.get("CAPSIZE", "60"))

def dur(f):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())
D, E = dur(raw), dur(END)

W = [w for w in json.load(open(words)) if not w["text"].startswith("[")]
sents, cur = [], []
for w in W:
    cur.append(w)
    if w["text"][-1] in ".!?":
        sents.append(cur); cur = []
if cur: sents.append(cur)
def ts(t):
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"
ev = []
for i, s in enumerate(sents):
    a = s[0]["start"] + VO_DELAY
    b = (sents[i + 1][0]["start"] + VO_DELAY) if i + 1 < len(sents) else s[-1]["end"] + VO_DELAY + 0.5
    if i == 0: a = 0
    ev.append((a, b, " ".join(w["text"] for w in s)))
ev.append((ev[-1][1], D, tail))
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Jost,{CAP},&H00EFF3F2,&H00EFF3F2,&H00141A10,&H00141A10,1,0,0,0,100,100,0,0,3,16,0,2,90,90,{mv},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},Cap,,0,0,0,,{t}\n" for a, b, t in ev)
open(f"{FX}/reels/{name}.ass", "w").write(ass)
total = D + E
fc = (f"[1:v]tpad=stop_mode=clone:stop_duration={D}[h];"
      f"[0:v][h]overlay=0:0:shortest=0:eof_action=repeat,trim=0:{D},setpts=PTS-STARTPTS,"
      f"ass={FX}/reels/{name}.ass:fontsdir={FONTS},setsar=1,fps=30[m];"
      f"[2:v]setsar=1,fps=30[e];[m][e]concat=n=2:v=1:a=0,format=yuv420p[v];"
      f"[3:a]adelay={int(VO_DELAY*1000)}|{int(VO_DELAY*1000)},apad=whole_dur={total},atrim=0:{total}[au]")
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", raw, "-i", hook, "-i", END, "-i", vo, "-filter_complex", fc,
                "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-preset", "veryfast", "-crf", "19",
                "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-movflags", "+faststart", out], check=True)
print("ok", out, round(total, 2))
