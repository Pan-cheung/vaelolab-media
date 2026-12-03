# Long Lab demo recorder (45 to 60 s Reels) with scripted camera moves.
# Usage: python3 rec2.py <slug> <out.mp4> <events.json>
import sys, time, json, shutil, subprocess
from playwright.sync_api import sync_playwright
slug, out, evout = sys.argv[1:4]
W, H = 1080, 1920
BASE = "http://localhost:8765"
CFG = {'rube-goldberg-form': dict(zoom=0.72, top=560, dur=46.2, T=380, B=1690),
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

EV = {}
def ev(k, t): EV[k] = round(t, 2)

def run_rube(page, at, now):
    go(page, '.rgf-btn'); at(2.9); tap(page)                       # caged Send: "answer every question first"
    at(3.3); cam(page, '.rgf-end', 1.45, 1000)
    at(7.0); cam(page)                                             # wide: machine
    at(12.2); cam(page, '#rgf-name', 1.5, 980)
    go(page, '#rgf-name'); tap(page); page.keyboard.type('Mia', delay=160); ev('q1', now())
    at(14.8); cam(page, '.rgf-chips', 1.5, 980)
    go(page, '.rgf-chips label', 1); at(15.6); tap(page); ev('q2', now())
    at(17.8); cam(page, '#rgf-topic', 1.5, 980)
    go(page, '#rgf-topic'); at(18.6); page.select_option('#rgf-topic', 'Marketing'); ev('q3', now())
    at(20.9); cam(page, '.rgf-end', 1.35, 1000)
    t0 = now()
    while page.get_attribute('.rgf-btn', 'aria-disabled') == 'true' and now() - t0 < 12: time.sleep(0.03)
    ev('unlock', now())
    at(max(now(), 24.9)); go(page, '.rgf-btn', steps=12); tap(page); ev('sent', now())
    at(27.6)
    # second run, used as background for the later sections
    page.goto(f"{BASE}/lab/{slug}.html", wait_until='networkidle'); page.evaluate(ISOLATE, CFG); pos[:] = [W - 140, H - 300]
    at(35.0); cam(page, 'figure.lab-stage', 0.8, 1240, 600, 1690)
    at(36.0); go(page, '#rgf-name'); tap(page); page.keyboard.type('Theo', delay=150)
    at(39.0); cam(page, 'figure.lab-stage', 1.0, 1120, 470, 1690)
    at(38.5); go(page, '.rgf-chips label', 0); tap(page)
    at(40.5); go(page, '#rgf-topic'); page.select_option('#rgf-topic', 'Design')
    at(CFG['dur'])

def run_decoy(page, at, now):
    go(page, '.ds-real', steps=10); at(1.3); tap(page); ev('split', now())
    at(4.5); cam(page, '.ds-stage', 1.3, 1000)
    fakes = page.locator('.ds-fake')
    def pick_fake():
        for i in range(fakes.count()):
            c = fakes.nth(i).get_attribute('class') or ''
            if 'is-gone' not in c and fakes.nth(i).bounding_box(): return i
    i = pick_fake(); at(8.6); go(page, '.ds-fake', i, 16); tap(page); ev('fake1', now())
    i = pick_fake(); at(12.5); go(page, '.ds-fake', i, 16); tap(page); ev('fake2', now())
    at(16.4); go(page, '.ds-real', steps=16); at(17.0); tap(page); ev('win', now())
    at(17.9); cam(page, '.ds-status', 1.6, 1000)
    at(21.0); cam(page)
    go(page, '.ds-again', steps=14); at(22.6); tap(page)
    go(page, '.ds-real', steps=12); at(23.6); tap(page)
    at(27.2); i = pick_fake(); go(page, '.ds-fake', i, 14); tap(page)
    at(29.5); go(page, '.ds-real', steps=14); tap(page)
    at(31.5)
    if page.locator('.ds-again').is_visible(): go(page, '.ds-again', steps=14); tap(page)
    else: page.evaluate("() => { const a = document.querySelector('.ds-again'); a.hidden = false; a.click(); }")
    at(35.9); page.mouse.move(W - 120, H - 260); pos[:] = [W - 120, H - 260]
    page.focus('.ds-real'); at(36.6); page.keyboard.press('Enter'); ev('kbd', now())
    at(37.2); cam(page, '.ds-status', 1.5, 1000)
    at(40.0); cam(page)
    at(41.0)
    if page.locator('.ds-again').is_visible(): go(page, '.ds-again', steps=14); tap(page)
    go(page, '.ds-real', steps=12); at(42.3); tap(page)
    at(CFG['dur'])

def run_ring(page, at, now):
    x, y = center(page, '.tr-btn'); glide(page, x - 60, y + 30, 10)
    page.evaluate("""() => {
      const ring = document.querySelector('.tr-ring'), btn = document.querySelector('.tr-btn');
      window.__arm = null; window.__hits = [];
      function loop() {
        const g = parseFloat(getComputedStyle(ring).getPropertyValue('--g')), op = parseFloat(ring.style.opacity || '1');
        if (window.__arm === 'perfect' && Math.abs(g) < 1.0 && op > 0.5) { window.__arm = null; btn.click(); window.__hits.push(['p', performance.now()]); flash(); }
        if (window.__arm === 'early' && g > 18 && g < 24) { window.__arm = null; btn.click(); window.__hits.push(['e', performance.now()]); flash(); }
        requestAnimationFrame(loop);
      }
      function flash() { const d = document.getElementById('rec-dot'); d.style.transform = 'scale(.7)'; setTimeout(() => d.style.transform = 'scale(1)', 110); }
      loop();
    }""")
    def arm(m, t):
        at(t); page.evaluate("m => window.__arm = m", m)
        t0 = now()
        while page.evaluate("() => window.__arm") and now() - t0 < 2.4: time.sleep(0.02)
        return now()
    ev('p1', arm('perfect', 3.6))
    ev('p2', arm('perfect', 5.0))
    at(8.1); cam(page, '.tr-streak', 1.5, 1050)
    ev('p3', arm('perfect', 8.3)); ev('p4', arm('perfect', 9.4)); ev('p5', arm('perfect', 10.5))
    at(11.6); cam(page, '.tr-btn', 1.5, 980)
    ev('early', arm('early', 13.4))
    at(14.6); cam(page, '.tr-status', 1.55, 1000)
    at(18.2); cam(page)
    for k, t in enumerate((20.0, 21.4, 22.8, 24.2, 26.0, 27.4, 29.0, 30.6)):
        arm('perfect' if k % 3 != 2 else 'early', t)
    at(33.6)
    for t in (35.0, 36.4, 38.0, 39.6): arm('perfect', t)
    at(CFG['dur'])

RUN = {'decoy-shuffle-button': run_decoy, 'rube-goldberg-form': run_rube, 'timing-ring-button': run_ring}
tmp = f"/tmp/fxrec2/{slug}"; shutil.rmtree(tmp, ignore_errors=True)
with sync_playwright() as p:
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={'width': W, 'height': H}, record_video_dir=tmp, record_video_size={'width': W, 'height': H}, color_scheme='light')
    page = ctx.new_page(); t0 = time.time()
    errs = []; page.on('pageerror', lambda e: errs.append(str(e)))
    page.goto(f"{BASE}/lab/{slug}.html", wait_until='networkidle')
    page.evaluate(ISOLATE, CFG)
    page.mouse.move(*pos)
    time.sleep(1.0); ts = time.time()
    now = lambda: time.time() - ts
    def at(t):
        d = t - now()
        if d > 0: time.sleep(d)
    RUN[slug](page, at, now); te = time.time()
    vid = page.video.path(); ctx.close(); br.close()
print('errors', errs)
json.dump(EV, open(evout, 'w')); print(EV)
s, e = ts - t0, te - t0
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(s), '-to', str(e), '-i', vid, '-an', '-r', '30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out], check=True)
print('ok', out, round(e - s, 2))
