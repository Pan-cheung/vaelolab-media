# Record a Website Lab demo as a 1080x1920 clip, leaving room on top for the
# kinetic hook overlay and at the bottom for captions.
# Usage: python3 rec_fx.py <slug> <out.mp4> [zoom]
import sys, time, json, shutil, subprocess
from playwright.sync_api import sync_playwright
slug, out = sys.argv[1], sys.argv[2]
zoom = float(sys.argv[3]) if len(sys.argv) > 3 else 0.86
W, H = 1080, 1920
BASE = "http://localhost:8765"
TOP, BOTTOM = int(sys.argv[4]) if len(sys.argv) > 4 else 600, 400
ISOLATE = """
() => {
  const st = document.querySelector('figure.lab-stage');
  const wrap = document.createElement('div'); wrap.id = 'rec-wrap';
  wrap.style.cssText = 'position:fixed;inset:0;z-index:99999;background:#133621;display:flex;align-items:center;justify-content:center;padding:TOPpx 0 BOTTOMpx;box-sizing:border-box;';
  const inner = document.createElement('div'); inner.id = 'rec-inner'; inner.style.cssText = 'width:460px;';
  inner.appendChild(st); wrap.appendChild(inner); document.body.appendChild(wrap);
  st.querySelectorAll('figcaption').forEach(e => e.remove());
  document.querySelectorAll('.to-top,.back-to-top,[class*=totop],[class*=to-top]').forEach(e => e.style.display='none');
  inner.style.zoom = (1080*ZOOM/460).toFixed(3);
  const dot = document.createElement('div'); dot.id = 'rec-dot';
  dot.style.cssText = 'position:fixed;z-index:100000;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;background:rgba(244,217,108,.85);box-shadow:0 0 0 5px rgba(244,217,108,.35);pointer-events:none;left:-100px;top:-100px;transition:transform .12s;';
  document.body.appendChild(dot);
  document.addEventListener('pointermove', e => { dot.style.left = e.clientX + 'px'; dot.style.top = e.clientY + 'px'; }, true);
  document.addEventListener('pointerdown', () => { dot.style.transform = 'scale(.75)'; }, true);
  document.addEventListener('pointerup', () => { dot.style.transform = 'scale(1)'; }, true);
  document.documentElement.style.overflow = 'hidden';
  return true;
}""".replace('TOP', str(TOP)).replace('BOTTOM', str(BOTTOM)).replace('ZOOM', str(zoom))

def center(page, sel, nth=0):
    b = page.locator(sel).nth(nth).bounding_box(); return b['x'] + b['width'] / 2, b['y'] + b['height'] / 2, b
pos = [W - 140, H - 300]
def glide(page, x1, y1, steps=24, pause=0.016):
    x0, y0 = pos
    for i in range(1, steps + 1):
        t = i / steps; t = t * t * (3 - 2 * t)
        page.mouse.move(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); time.sleep(pause)
    pos[:] = [x1, y1]
def tap(page):
    page.mouse.down(); time.sleep(0.08); page.mouse.up()

def run_decoy(page, at):
    x, y, _ = center(page, '.ds-real'); glide(page, x, y, 10); at(0.35); tap(page)
    at(3.6)
    fakes = page.locator('.ds-fake')
    for i in range(fakes.count()):
        if fakes.nth(i).is_visible():
            fx, fy, _ = center(page, '.ds-fake', i); glide(page, fx, fy, 20); at(4.4); tap(page); break
    at(6.0)
    for i in range(fakes.count()):
        try:
            if fakes.nth(i).is_visible() and 'is-gone' not in (fakes.nth(i).get_attribute('class') or ''):
                fx, fy, _ = center(page, '.ds-fake', i); glide(page, fx, fy, 20); at(6.8); tap(page); break
        except Exception: pass
    at(8.4); rx, ry, _ = center(page, '.ds-real'); glide(page, rx, ry, 22); at(9.2); tap(page)
    at(12.6)

def run_rube(page, at):
    x, y, _ = center(page, '#rgf-name'); glide(page, x, y, 10); at(0.3); tap(page)
    page.keyboard.type('Mia', delay=140)
    at(2.6); x, y, _ = center(page, '.rgf-chips label', 1); glide(page, x, y, 22); at(3.3); tap(page)
    at(5.2); x, y, b = center(page, '#rgf-topic'); glide(page, x, y, 22); at(5.9)
    page.select_option('#rgf-topic', 'Marketing')
    at(8.4); x, y, _ = center(page, '.rgf-btn'); glide(page, x, y, 22); at(10.4); tap(page)
    at(13.0)

def run_ring(page, at):
    x, y, _ = center(page, '.tr-btn'); glide(page, x + 20, y + 10, 10)
    page.mouse.move(x - 60, y + 30); pos[:] = [x - 60, y + 30]
    # tap a few times across the ring cycles; grading shows what timing earned
    for t in (1.25, 2.45, 3.65, 4.85):
        at(t); page.mouse.click(*pos)
    at(5.3); page.mouse.click(*pos)   # deliberately early: still claims the offer
    for t in (6.5, 7.7, 8.9, 10.1, 11.3):
        at(t); page.mouse.click(*pos)
    at(12.4)

RUN = {'decoy-shuffle-button': run_decoy, 'rube-goldberg-form': run_rube, 'timing-ring-button': run_ring}
tmp = f"/tmp/fxrec/{slug}"; shutil.rmtree(tmp, ignore_errors=True)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={'width': W, 'height': H}, record_video_dir=tmp, record_video_size={'width': W, 'height': H}, color_scheme='light')
    page = ctx.new_page(); t0 = time.time()
    errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(f"{BASE}/lab/{slug}.html", wait_until='networkidle')
    page.evaluate(ISOLATE)
    page.mouse.move(*pos)
    time.sleep(1.2); ts = time.time()
    def at(t):
        d = t - (time.time() - ts)
        if d > 0: time.sleep(d)
    RUN[slug](page, at); te = time.time()
    vid = page.video.path(); ctx.close(); br.close()
print('errors', errs)
s, e = ts - t0, te - t0
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-to', str(e), '-i', vid, '-an', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], check=True)
print('ok', out, round(e - s, 2))
