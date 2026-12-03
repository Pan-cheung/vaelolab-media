"""Render a Vaelolab Reel effect template to video.

Usage: python3 render.py TEMPLATE CONFIG.json OUTNAME [--alpha] [--fps 30] [--stills 0.5,1.2,3]
Writes out/OUTNAME.mp4 (and out/OUTNAME_alpha.mov with --alpha).
Duration comes from CONFIG["duration"] (seconds).
"""
import json, sys, subprocess, shutil, argparse, pathlib

HERE = pathlib.Path(__file__).resolve().parent
TPL = HERE / "templates"
OUT = HERE / "out"

ap = argparse.ArgumentParser()
ap.add_argument("template"); ap.add_argument("config"); ap.add_argument("name")
ap.add_argument("--alpha", action="store_true"); ap.add_argument("--fps", type=int, default=30)
ap.add_argument("--stills", default="")
a = ap.parse_args()

cfg = json.loads(pathlib.Path(a.config).read_text())
dur = float(cfg.get("duration", 3))
frames = round(dur * a.fps)
logo = (TPL / "logo-dark-animated.svg").read_text()
init = f"window.CFG={json.dumps(cfg)};window.LOGO={json.dumps(logo)};"

from playwright.sync_api import sync_playwright

def run(alpha):
    fdir = OUT / f"_frames_{a.name}{'_a' if alpha else ''}"
    shutil.rmtree(fdir, ignore_errors=True); fdir.mkdir(parents=True)
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
        pg = b.new_page(viewport={"width": 1080, "height": 1920})
        errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
        pg.add_init_script(init + ("document.addEventListener('DOMContentLoaded',()=>document.body.classList.add('alpha'));" if alpha else ""))
        bgcls = cfg.get("bg")
        pg.goto((TPL / f"{a.template}.html").as_uri())
        pg.evaluate("document.fonts.ready")
        if bgcls and not alpha:
            pg.evaluate(f"document.body.classList.add('{bgcls}')")
        pg.wait_for_timeout(300)
        if errs: raise SystemExit("page errors: " + "; ".join(errs))
        for i in range(frames):
            t = i / a.fps
            pg.evaluate("t=>{document.getAnimations().forEach(x=>{x.pause();x.currentTime=t*1000});window.__tick&&window.__tick()}", t)
            pg.screenshot(path=str(fdir / f"f{i:05d}.png"), omit_background=alpha)
        for s in [x for x in a.stills.split(",") if x]:
            pg.evaluate("t=>{document.getAnimations().forEach(x=>{x.pause();x.currentTime=t*1000});window.__tick&&window.__tick()}", float(s))
            pg.screenshot(path=str(OUT / f"{a.name}_still_{s}s.png"), omit_background=alpha)
        b.close()
    src = ["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(a.fps), "-i", str(fdir / "f%05d.png")]
    if alpha:
        subprocess.run(src + ["-c:v", "prores_ks", "-profile:v", "4444", "-pix_fmt", "yuva444p10le", str(OUT / f"{a.name}_alpha.mov")], check=True)
    else:
        subprocess.run(src + ["-f", "lavfi", "-t", str(dur), "-i", "anullsrc=r=48000:cl=stereo",
                              "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                              "-c:a", "aac", "-shortest", "-movflags", "+faststart", str(OUT / f"{a.name}.mp4")], check=True)
    shutil.rmtree(fdir)

run(False)
if a.alpha:
    a.stills = ""
    run(True)
print("done", a.name)
