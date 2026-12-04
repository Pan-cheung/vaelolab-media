# Long Lab demo recorder (45 to 60 s Reels) with scripted camera moves.
# Usage: python3 rec2.py <slug> <out.mp4> <events.json>
import sys, time, json, shutil, subprocess
from playwright.sync_api import sync_playwright
slug, out = sys.argv[1], sys.argv[2]
W, H = 1080, 1920
BASE = "http://localhost:8765"
CFG = {'magnetic-button': dict(zoom=0.86, top=640, dur=10.0, T=600, B=1520), 'orbit-radio-buttons': dict(zoom=0.86, top=640, dur=10.0, T=600, B=1520), 'awkward-slider': dict(zoom=0.86, top=640, dur=10.0, T=600, B=1520), 'rube-goldberg-form': dict(zoom=0.72, top=560, dur=46.2, T=380, B=1690),
       'decoy-shuffle-button': dict(zoom=0.86, top=600, dur=49.2, T=220, B=1520),
       'timing-ring-button': dict(zoom=0.86, top=600, dur=43.4, T=220, B=1520)}[slug]
ISOLATE = """
(c) => {
  const st = document.querySelector('figure.lab-stage');
  const wrap = document.createElement('div'); wrap.id = 'rec-wrap';
  wrap.style.cssText = 'position:fixed;inset:0;z-index:99999;background:#133621;display:flex;align-items:center;justify-content:center;padding:'+c.top+'px 0 400px;box-sizing:border-box;transform-origin:0 0;transition:transform .75s cubic-bezier(.65,0,.35,1);';
  const bd = document.createElement('div'); bd.style.cssText='position:fixed;inset:-200px;z-index:99998;background:#133621;'; document.body.appendChild(bd);
  const inner = document.createElement('div'); inner.id = 'rec-inner'; inner.style.cssText = 'width:460px;';
  inner.appendChild(st); wrap.appendChild(inner); document.body.appendChild(wrap);
  st.querySelectorAll('figcaption').forEach(e => e.remove());
  inner.style.zoom = (1080*c.zoom/460).toFixed(3);
  const dot = document.createElement('div'); dot.id = 'rec-dot';
  dot.style.cssText = 'position:fixed;z-index:100000;width:44px;height:44px;margin:-22px 0 0 -22px;border-radius:50%;background:rgba(244,217,108,.85);box-shadow:0 0 0 6px rgba(244,217,108,.35);pointer-events:none;left:-100px;top:-100px;transition:transform .12s;';
  document.body.appendChild(dot);
  document.addEventListener('pointermove', e => { dot.style.left = e.clientX + 'px'; dot.style.top = e.clientY + 'px'; }, true);
  document.addEventListener('pointerdown', () => { dot.style.transform = 'scale(.7)'; }, true);
  document.addEventListener('pointerup', () => { dot.style.transform = 'scale(1)'; }, true);
  document.documentElement.style.overflow = 'hidden';
  window.__cam = {s: 1, tx: 0, ty: 0};
  window.camTo = (sel, s, cy, T, B) => {
    const w = document.getElementById('rec-wrap'), c = window.__cam;
    T = T || c.T || 20; B = B || c.B || 1900; c.T = T; c.B = B;
    if (!sel) { c.s = 1; c.tx = 0; c.ty = 0; w.style.transform = ''; return; }
    const r = document.querySelector(sel).getBoundingClientRect();
    const px = (r.left + r.width / 2 - c.tx) / c.s, py = (r.top + r.height / 2 - c.ty) / c.s;
    const f = document.querySelector('figure.lab-stage').getBoundingClientRect();
    const fl = (f.left - c.tx) / c.s, ft = (f.top - c.ty) / c.s, fw = f.width / c.s, fh = f.height / c.s;
    s = Math.min(s, 1040 / fw, (B - T) / fh);
    let tx = 540 - s * px, ty = (cy || 1020) - s * py;
    tx = Math.min(Math.max(tx, 20 - s * fl), 1060 - s * (fl + fw));
    ty = Math.min(Math.max(ty, B - s * (ft + fh)), T - s * ft);
    c.s = s; c.tx = tx; c.ty = ty;
    w.style.transform = `translate(${tx}px,${ty}px) scale(${s})`;
  };
  return true;
}"""

pos = [W - 140, H - 300]
def center(page, sel, nth=0):
    nth = nth or 0
    for _ in range(40):
        b = page.locator(sel).nth(nth).bounding_box()
        if b: break
        time.sleep(0.05)
    return b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
def glide(page, x1, y1, steps=20):
    x0, y0 = pos
    for i in range(1, steps + 1):
        t = i / steps; t = t * t * (3 - 2 * t)
        page.mouse.move(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t); time.sleep(0.016)
    pos[:] = [x1, y1]
def tap(page):
    page.mouse.down(); time.sleep(0.07); page.mouse.up()
def go(page, sel, nth=0, steps=20):
    x, y = center(page, sel, nth); glide(page, x, y, steps)
def cam(page, sel=None, s=1.0, cy=1020, T=None, B=None):
    page.evaluate("([a,b,c,d,e]) => camTo(a,b,c,d,e)", [sel, s, cy, T or CFG['T'], B or CFG['B']]); time.sleep(0.8)


def run_magnetic(page, at, now):
    cx, cy = center(page, '.mg-btn')
    pos[:] = [cx + 260, cy + 220]; page.mouse.move(*pos)
    glide(page, cx + 120, cy + 60, 30); at(1.4)
    glide(page, cx - 140, cy - 70, 40); at(2.8)
    glide(page, cx + 200, cy + 150, 40); at(4.0)
    glide(page, cx - 60, cy + 90, 30); at(5.2)
    cx, cy = center(page, '.mg-btn'); glide(page, cx + 8, cy + 4, 35); at(6.4); tap(page)
    at(CFG['dur'])
def run_orbit(page, at, now):
    def tp(i):
        x, y = center(page, '.orb-planet', i); glide(page, x, y, 16); tap(page)
    x, y = center(page, '.orb-planet', 3); pos[:] = [x, y]; page.mouse.move(x, y); tap(page)
    at(2.2); tp(0); at(4.4); tp(2); at(6.6); tp(1); at(8.6); tp(2)
    at(CFG['dur'])
def run_awkward(page, at, now):
    rb = page.locator('.aw-range').bounding_box()
    thumb = 52 * (1080 * 0.86 / 460)
    sx = lambda v: rb['x'] + thumb / 2 + (rb['width'] - thumb) * v / 4
    y = rb['y'] + rb['height'] / 2
    page.mouse.move(sx(1), y); pos[:] = [sx(1), y]; page.mouse.down()
    glide(page, sx(2), y, 16); at(1.0); glide(page, sx(3), y, 16); at(2.0); glide(page, sx(4) + 12, y, 16)
    at(5.4); glide(page, sx(2), y, 22); page.mouse.up(); at(6.6)
    page.mouse.down(); glide(page, sx(4) + 12, y, 20); at(CFG['dur'] - 0.2); page.mouse.up()
    at(CFG['dur'])
RUN = {'magnetic-button': run_magnetic, 'orbit-radio-buttons': run_orbit, 'awkward-slider': run_awkward}
tmp = f"/tmp/fxrec4/{slug}"; shutil.rmtree(tmp, ignore_errors=True)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={'width': W, 'height': H}, record_video_dir=tmp, record_video_size={'width': W, 'height': H}, color_scheme='light')
    page = ctx.new_page(); t0 = time.time()
    page.goto(f"{BASE}/lab/{slug}.html", wait_until='networkidle')
    page.evaluate(ISOLATE, CFG); page.mouse.move(*pos)
    time.sleep(1.0); ts = time.time()
    now = lambda: time.time() - ts
    def at(t):
        d = t - now()
        if d > 0: time.sleep(d)
    RUN[slug](page, at, now); te = time.time()
    vid = page.video.path(); ctx.close(); br.close()
s, e = ts - t0, te - t0
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-to', str(e), '-i', vid, '-an', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], check=True)
print('ok', slug)
