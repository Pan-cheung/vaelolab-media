# BARE single component recorder for short Reels (component fills a 320x400 stage; actions follow the voice). Based on countdown/rec7.py
# Hybrid phone recorder: plays a Lab component inside a small fictional shop page at real phone size (320x672, 2.44x).
# Usage: python3 rec7.py <slug> <out.mp4>   (serve the vaelolab repo on port 8765 first)
import sys, time, base64, json, shutil, os, subprocess
from playwright.sync_api import sync_playwright
slug, out = sys.argv[1], sys.argv[2]
W, H, D = 320, 400, 3.125   # a narrow phone, so the component reads large in the Reel; frames come out 780x1638
VW, VH = 1000, 1250
SHOP = {  # fictional shop name, headline, line, then footer rows; say in the caption that the shops are made up
 'hold-to-confirm-button': ('Nook Books', 'Clear your wishlist?', '3 saved books will go.', 1.12, 8.4),
 'decoy-shuffle-button': ('Crumb Bakery', 'Find the real deal', 'Sourdough out of the oven at 8.', 1.0, 8.4),
 'scratch-card-reveal': ('Pine Street Cafe', 'Scratch today\'s card', 'One card for each visit.', 1.0, 6.2),
 'tear-off-coupon': ('Bowl & Broth', 'Lunch is on sale', 'Tear it. Keep it. Eat.', 1.0, 7.2),
 'naughty-submit-button': ('Olive Clay Studio', 'Book a clay class', 'Saturdays at 10. Aprons included.', 1.0, 12.2),
 'decoding-text-input': ('Juniper Table', 'Book your brunch', 'Tell us the occasion.', 1.0, 9.0),
 'eject-clear-input': ('Lucky Dumpling', 'Search the menu', 'Find your favourite dish.', 1.0, 8.4),
 'proactive-toggle-switch': ('Fern Hair Studio', 'Booking options', 'Set them before you pay.', 1.0, 8.0),
 'kintsugi-slider': ('Glaze Pottery Cafe', 'Send a gift card', 'Pick an amount.', 1.0, 6.6),
 'stubborn-slider': ('Harbour Kitchen', 'Book a table', 'Brunch and dinner, daily.', 1.0, 9.4),
 'firefly-background': ('Juniper Patio Bar', 'Patio nights', 'Drinks under the lights.', 1.0, 8.0),
 'vine-wrap-card': ('Cedar & Twine', 'Winter workshops', '', .86, 8.4),
 'cat-ear-card': ('Whisker Spa', 'Book grooming', 'Cats only. Quiet rooms.', .92, 8.4),
 'gulp-order-bag': ('Sunrise Bakehouse', 'Order for pickup', 'Ready from 8 in the morning.', .9, 8.6),
 'slingshot-slider': ('Fig & Fennel Catering', 'Plan your party', 'Platters for 10 to 150 guests.', 1.0, 8.6),
 'depth-tilt-card': ('Rye & Ember Bakery', 'This weekend', 'Boxes ready from 9 on Saturday.', .9, 8.4),
 'anamorphic-offer-card': ('Petal Lane Florist', 'This week\'s offer', 'Can you read it?', .9, 8.6),
 'puzzle-unlock-button': ('Spoke & Chain Bikes', 'Fix the offer', 'Six pieces. One code.', .9, 9.0),
 'pixel-crate-reveal': ('Copper Kettle Cafe', 'Today\'s deal', 'Crack the crate.', .9, 8.4),
 'cloth-unveil-card': ('Hearth & Hollow', 'Something new', 'Out of the oven Friday.', .74, 9.2),
 'magnetic-button': ('Gearbox Cycles', 'Spring tune ups', 'Drop in or book a slot.', .9, 8.4),
 'timing-ring-button': ('Morning Rook Cafe', 'Coffee break?', 'Tap when the ring lands.', .95, 9.0),
 'rube-goldberg-form': ('Little Loaf Bakery', 'Get our letter', 'Recipes and new bakes.', .7, 12.0),
 'orbit-radio-buttons': ('Wild Iris Florist', 'Order flowers', 'Same day in town.', 1.0, 9.0),
 'awkward-slider': ('Red Lantern Noodles', 'Order online', 'Pickup in 15 minutes.', 1.04, 9.6)}
DEC14 = ('magnetic-button', 'timing-ring-button', 'rube-goldberg-form', 'orbit-radio-buttons', 'awkward-slider')
DEC4 = ('depth-tilt-card', 'anamorphic-offer-card', 'puzzle-unlock-button', 'pixel-crate-reveal', 'cloth-unveil-card')
shop, h1, sub, z, DUR = SHOP[slug]; z, DUR = {'kintsugi-slider': (1.0, 14.0), 'gulp-order-bag': (.86, 13.5), 'cloth-unveil-card': (.9, 14.5)}[slug]
TOFF = float(os.environ.get('TOFF', 0)); DUR += TOFF   # TOFF delays the tear off actions so they land on the voice (Dec 15)
if slug == 'tear-off-coupon': W, H, D = 400, 840, 1.95   # the coupon needs a wider phone, with side room for the stub
ISO = """([shop,h1,sub]) => {
  const st = document.querySelector('figure.lab-stage'); st.querySelectorAll('figcaption').forEach(e => e.remove());
  const w = document.createElement('div'); w.id='rec';
  w.style.cssText='position:fixed;inset:0;z-index:99999;background:#fff;display:flex;flex-direction:column;font-family:Jost,sans-serif;color:#101a14';
  w.innerHTML = true ? '<div id="slot" style="flex:1;display:flex;align-items:center;justify-content:center;min-height:0"></div>' : `<div style="background:#133621;color:#F2F3EF;padding:46px 18px 12px;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:21px"><span>${shop}</span><span style="display:grid;gap:5px">${'<i style="display:block;width:24px;height:3px;border-radius:2px;background:#EBD269"></i>'.repeat(3)}</span></div>
  <div style="padding:20px 14px 2px;text-align:center"><div style="font-weight:700;font-size:31px;line-height:1.1">${h1}</div><div style="font-size:18px;margin-top:8px;color:#46534a">${sub}</div></div>
  <div id="slot" style="flex:1;display:flex;align-items:center;justify-content:center;min-height:0"></div>
  <div style="background:#F2F3EF;padding:14px 18px 28px;display:flex;justify-content:space-around;font-weight:600;font-size:17px;color:#133621"><span>Menu</span><span>Hours</span><span>Find us</span></div>`;
  document.body.appendChild(w); const s = w.querySelector('#slot'); s.appendChild(st);
  st.style.cssText='width:100%;margin:0;border:0;background:transparent;box-shadow:none;padding:0'; 
  document.documentElement.style.overflow='hidden';
  const d = document.createElement('div');
  d.style.cssText='position:fixed;z-index:100000;width:40px;height:40px;margin:-20px 0 0 -20px;border-radius:50%;background:rgba(235,210,105,.72);border:3px solid rgba(16,26,20,.55);box-sizing:border-box;pointer-events:none;left:-100px;top:-100px;transition:transform .1s';
  document.body.appendChild(d);
  document.addEventListener('pointermove', e => { d.style.left=e.clientX+'px'; d.style.top=e.clientY+'px'; }, true);
  document.addEventListener('pointerdown', () => d.style.transform='scale(.72)', true);
  document.addEventListener('pointerup', () => d.style.transform='', true);
  // an invisible ticking pixel keeps screencast frames coming
  const k=document.createElement('div');k.style.cssText='position:fixed;right:0;bottom:0;width:1px;height:1px;z-index:100001';document.body.appendChild(k);let n=0;(function f(){k.style.background=(n++%2)?'#eee':'#eef';requestAnimationFrame(f)})();
}"""
pos = [280, 380]; frames = []
def main(p):
    br = p.chromium.launch(executable_path="/usr/bin/google-chrome", args=["--no-sandbox"])
    ctx = br.new_context(viewport={'width': W, 'height': H}, device_scale_factor=D, color_scheme='light')
    if slug == 'anamorphic-offer-card': ctx.add_init_script("Math.random=()=>0.5")   # sweet spot in the middle, as in rec4
    else: ctx.add_init_script("(()=>{let k=%d;Math.random=()=>{k=(k*16807)%%2147483647;return (k-1)/2147483646}})()" % int(os.environ.get('SEED', 11)))
    pg = ctx.new_page(); pg.goto(f"http://localhost:8765/lab/{slug}.html", wait_until='networkidle')
    pg.evaluate(ISO, [shop, h1, sub])
    if slug == 'tear-off-coupon': pg.add_style_tag(content='#slot{padding:0 26px 0 0} figure.lab-stage,figure.lab-stage *{overflow:visible!important} .tc-hint{visibility:hidden}')
    if slug in DEC4: pg.add_style_tag(content='.dp-help,.an-intro,.an-help,.pz-intro,.cu-help,.pc-hint,.pc-skip,.pz-actions,.cu-again,.cu-status{display:none!important}')
    if slug in DEC14: pg.add_style_tag(content='.tr-help,.rgf-hint{display:none!important}')
    if z != 1 and slug in ('vine-wrap-card', 'cat-ear-card', 'gulp-order-bag') + DEC4 + DEC14: pg.evaluate(f"document.querySelector('figure.lab-stage').style.zoom={z}")
    pg.evaluate("document.querySelectorAll('figure.lab-stage p').forEach(p => { if (/^Point at/.test(p.textContent.trim())) p.remove() })")
    if slug == 'gulp-order-bag': pg.add_style_tag(content='.gp-status,.gp-clear{display:none!important}.gp-bag{transform:scale(1.25);margin:14px 0}')
    pg.evaluate("window.dispatchEvent(new Event('resize'))"); pg.wait_for_timeout(700)
    cdp = ctx.new_cdp_session(pg)
    def fr(e): frames.append((e['metadata']['timestamp'], e['data'])); cdp.send('Page.screencastFrameAck', {'sessionId': e['sessionId']})
    cdp.on('Page.screencastFrame', fr)
    cdp.send('Page.startScreencast', {'format': 'jpeg', 'quality': 92, 'maxWidth': VW, 'maxHeight': VH, 'everyNthFrame': 1})
    t0 = time.time(); M = {}
    def at(t):
        d = t - (time.time() - t0)
        if d > 0: pg.wait_for_timeout(d * 1000)
    def go(x, y, dur=.3):
        x0, y0 = pos; s = time.time()
        while True:
            u = min(1, (time.time() - s) / dur); e = u * u * (3 - 2 * u)
            pg.mouse.move(x0 + (x - x0) * e, y0 + (y - y0) * e)
            if u >= 1: break
            pg.wait_for_timeout(12)
        pos[:] = [x, y]
    def bx(sel, i=0): return pg.locator(sel).nth(i).bounding_box()
    def c(sel, i=0): b = bx(sel, i); return b['x'] + b['width'] / 2, b['y'] + b['height'] / 2
    def tap(): pg.mouse.down(); pg.wait_for_timeout(70); pg.mouse.up()
    dn, up = pg.mouse.down, pg.mouse.up
    if slug.startswith('kintsugi'):
        r = bx('.ks-range'); y = r['y'] + r['height'] / 2; X = lambda v: r['x'] + 12 + (r['width'] - 24) * (v - 25) / 275
        go(X(80), y, .01); dn()
        def rush(until, end):
            hi = True
            while time.time() - t0 < until: go(X(285 if hi else 45), y, .16); hi = not hi
            go(X(end), y, .15)
        rush(2.5, 240); at(3.35); up(); M['letgo'] = round(time.time() - t0, 2)
        at(6.1); dn(); go(X(100), y, 1.0); go(X(175), y, .8); up(); at(10.8); dn(); rush(12.6, 200); up()
    elif slug.startswith('gulp'):
        T = json.loads(os.environ['TAPS'])
        for i, (q, t) in enumerate(T): go(*c('.gp-add', q), .25); at(t); tap(); M.setdefault('taps', []).append(round(time.time() - t0, 2)); go(250, 330, .3) if i == len(T) - 1 else None
    elif slug.startswith('cloth'):
        b = bx('.cu-cover'); x, y0 = b['x'] + b['width'] * .55, b['y'] + b['height'] * .86
        go(x, y0, .01); dn(); go(x, y0 - b['height'] * .16, .5); go(x + 14, y0 - b['height'] * .1, .5); go(x - 10, y0 - b['height'] * .19, .5); go(x, y0 - b['height'] * .06, .5); up()
        at(4.0); go(x, y0, .3); dn(); go(x, y0 - b['height'] * .24, .6); at(4.95); up(); M['shy'] = round(time.time() - t0, 2)
        at(6.5); go(x - 30, y0, .3); at(6.9); dn(); go(x - 30, y0 - b['height'] * .75, .8); up(); M['lift'] = round(time.time() - t0, 2); at(8.6); go(300, 380, .5)
    at(DUR); cdp.send('Page.stopScreencast'); br.close(); return t0, M
with sync_playwright() as p: t0, M = main(p)
tmp = f"/tmp/recs/{slug}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
fs = [(max(0, t - t0), d) for t, d in frames]; L = []
for i, (t, d) in enumerate(fs):
    f = f"{tmp}/{i:05d}.jpg"; open(f, 'wb').write(base64.b64decode(d)); L.append((0 if i == 0 else t, f))
with open(f"{tmp}/l.txt", 'w') as o:
    for i, (t, f) in enumerate(L): o.write(f"file '{f}'\nduration {max(.001, (L[i + 1][0] if i + 1 < len(L) else DUR) - t):.4f}\n")
    o.write(f"file '{L[-1][1]}'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-vf', f'fps=30,scale={VW}:{VH}', '-t', str(DUR), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out], check=True)
print('ok', slug, len(frames), 'frames', json.dumps(M))
