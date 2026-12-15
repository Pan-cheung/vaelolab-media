# Hybrid phone recorder: plays a Lab component inside a small fictional shop page at real phone size (320x672, 2.44x).
# Usage: python3 rec7.py <slug> <out.mp4>   (serve the vaelolab repo on port 8765 first)
import sys, time, base64, json, shutil, os, subprocess
from playwright.sync_api import sync_playwright
slug, out = sys.argv[1], sys.argv[2]
W, H, D = 320, 672, 2.4375   # a narrow phone, so the component reads large in the Reel; frames come out 780x1638
VW, VH = 780, 1638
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
shop, h1, sub, z, DUR = SHOP[slug]
TOFF = float(os.environ.get('TOFF', 0)); DUR += TOFF   # TOFF delays the tear off actions so they land on the voice (Dec 15)
if slug == 'tear-off-coupon': W, H, D = 400, 840, 1.95   # the coupon needs a wider phone, with side room for the stub
ISO = """([shop,h1,sub]) => {
  const st = document.querySelector('figure.lab-stage'); st.querySelectorAll('figcaption').forEach(e => e.remove());
  const w = document.createElement('div'); w.id='rec';
  w.style.cssText='position:fixed;inset:0;z-index:99999;background:#fff;display:flex;flex-direction:column;font-family:Jost,sans-serif;color:#101a14';
  w.innerHTML = `<div style="background:#133621;color:#F2F3EF;padding:46px 18px 12px;display:flex;justify-content:space-between;align-items:center;font-weight:700;font-size:21px"><span>${shop}</span><span style="display:grid;gap:5px">${'<i style="display:block;width:24px;height:3px;border-radius:2px;background:#EBD269"></i>'.repeat(3)}</span></div>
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
pos = [280, 585]; frames = []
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
    if slug.startswith('hold'):
        x, y = c('.hc-btn'); x += 40; y += 8
        go(x, y, .4); at(.7); dn(); at(1.25); up(); at(2.8); dn(); at(3.65); up(); at(5.4); dn(); at(8.0); up()
    elif slug.startswith('decoy'):
        go(*c('.ds-real'), .6); at(2.0); tap(); at(2.5); go(280, 560, .5); at(5.35); go(*c('.ds-real'), .5); at(6.05); tap(); go(280, 565, .5)
    elif slug.startswith('scratch'):
        b = bx('.sc-foil'); X = lambda f: b['x'] + b['width'] * f; Y = lambda f: b['y'] + b['height'] * f
        go(X(.08), Y(.18), .15); dn()
        for i, f in enumerate((.18, .36, .54, .72, .9)): go(X(.94 if i % 2 == 0 else .06), Y(f + .05), .5); M.setdefault('rows', []).append(round(time.time() - t0, 2))
        up(); go(280, 570, .5)
    elif slug.startswith('tear'):
        b = bx('.tc-stub'); x, y = b['x'] + b['width'] / 2, b['y'] + b['height'] * .6
        o = TOFF; go(x + 70, y + 150, .2); go(x, y, .5 + o); at(.8 + o); dn(); go(x + 3, y + 66, .9); at(2.1 + o); up(); at(2.9 + o); go(x, y, .25); dn(); go(x + 4, y + 78, .9); at(4.3 + o); go(x + 4, y + 160, .35); M['torn'] = round(time.time() - t0, 2); up(); at(5.2 + o); go(350, 720, .4)
    elif slug.startswith('decoding'):
        go(*c('#dc-in'), .4); tap(); go(250, 520, .4); at(.6)
        for ch in 'Sunday brunch': pg.keyboard.type(ch); pg.wait_for_timeout(190)
        at(5.4)
        for _ in range(6): pg.keyboard.press('Backspace'); pg.wait_for_timeout(90)
        for ch in 'supper': pg.keyboard.type(ch); pg.wait_for_timeout(190)
    elif slug.startswith('eject'):
        go(*c('.ej-clear'), .8); at(3.4); tap(); M['eject'] = round(time.time() - t0, 2); at(5.3); pg.locator('.ej-input').focus(); go(*c('.ej-input'), .3)
        for ch in 'dumpling': pg.keyboard.type(ch); pg.wait_for_timeout(170)
    elif slug.startswith('proactive'):
        for i, t in ((1, 1.2), (2, 3.6), (0, 6.0)): go(*c('.pt-sw', i), .7); at(t); tap()
    elif slug.startswith('kintsugi'):
        r = bx('.ks-range'); y = r['y'] + r['height'] / 2; X = lambda v: r['x'] + 12 + (r['width'] - 24) * (v - 25) / 275
        go(X(80), y, .6); go(X(95), y, .9); at(2.0); dn(); go(X(290), y, .12); go(X(40), y, .12); go(X(270), y, .12); up(); M['crack'] = round(time.time() - t0, 2); at(4.6); dn(); go(X(150), y, 1.3); up()
    elif slug.startswith('stubborn'):
        w = bx('.ss-track'); y = w['y'] + w['height'] / 2; x0, _ = c('.ss-thumb')
        go(x0, y, .6); at(.8); dn(); go(w['x'] + w['width'] * .62, y, 1.4); at(3.6); go(w['x'] + w['width'] * 1.04, y, 1.4); at(6.3); up(); M['snap'] = round(time.time() - t0, 2); go(280, 600, .6)
    elif slug.startswith('firefly'):
        b = bx('.ff'); go(b['x'] + 30, b['y'] + b['height'] * .8, .2)
        for t, (fx, fy) in zip((2.4, 4.8, 7.2), ((.8, .3), (.25, .55), (.6, .8))): go(b['x'] + b['width'] * fx, b['y'] + b['height'] * fy, 1.6); at(t)
    elif slug.startswith('vine'):
        b = bx('.vw-card'); go(b['x'] + b['width'] * .7, b['y'] + b['height'] * .35, .6); M['grow'] = round(time.time() - t0, 2); at(2.4)
        go(b['x'] + b['width'] * .3, b['y'] + b['height'] * .5, .8); at(4.8); go(*c('.vw-btn'), .6); at(5.8); tap(); M['book'] = round(time.time() - t0, 2)
    elif slug.startswith('cat'):
        b = bx('.ce-card'); go(b['x'] + b['width'] * .5, b['y'] + b['height'] + 140, .2); at(.6)
        go(b['x'] + b['width'] * .3, b['y'] + b['height'] * .35, .8); M['perk'] = round(time.time() - t0, 2); at(2.8)
        go(b['x'] + b['width'] * .5, b['y'] + b['height'] + 160, .6); at(4.0); go(b['x'] + b['width'] * .75, b['y'] + b['height'] * .3, .6); at(5.6)
        go(*c('.ce-card button'), .5); at(6.4); tap(); M['book'] = round(time.time() - t0, 2)
    elif slug.startswith('gulp'):
        for i, t in ((1, 1.0), (2, 2.2), (0, 3.4)): go(*c('.gp-add', i), .6); at(t)
        for i, t in enumerate((4.25, 5.8, 7.5)): go(*c('.gp-add', i), .4); at(t); tap(); M.setdefault('taps', []).append(round(time.time() - t0, 2))
        go(280, 600, .4)
    elif slug.startswith('slingshot'):
        x, y = c('.sl-stone'); go(x + 60, y + 90, .4); at(1.2); go(x, y, .8); at(3.0); dn(); go(x - 40, y + 10, .8); go(x - 72, y + 18, .7); at(4.65); up(); M['fly'] = round(time.time() - t0, 2); at(5.6); go(280, 600, .8)
    elif slug.startswith('depth'):
        b = bx('.dp-card'); P = lambda fx, fy: (b['x'] + b['width'] * fx, b['y'] + b['height'] * fy)
        go(*P(1.05, .5), .2)
        for t, (fx, fy) in zip((1.0, 2.2, 3.4, 4.6, 5.6), ((.95, .08), (.05, .12), (.08, .92), (.92, .95), (.6, .35))): go(*P(fx, fy), .8); at(t)
        go(*c('.dp-cta'), .6); at(6.4); tap(); M['tap'] = round(time.time() - t0, 2)
    elif slug.startswith('anamorphic'):
        b = bx('.an-card'); P = lambda fx, fy: (b['x'] + b['width'] * fx, b['y'] + b['height'] * fy)
        go(*P(.9, .15), .2)
        for t, (fx, fy) in zip((1.3, 2.6, 3.9, 5.0), ((.12, .85), (.88, .78), (.25, .25), (.62, .6))): go(*P(fx, fy), 1.0); at(t)
        go(*P(.5, .5), .9); M['aligned'] = round(time.time() - t0, 2)
    elif slug.startswith('puzzle'):
        def slots(): return pg.evaluate("() => [...document.querySelectorAll('.pz-piece')].map(p => +p.style.getPropertyValue('--x') + 3 * +p.style.getPropertyValue('--y'))")
        t = .5
        for s_ in range(6):
            sl = slots()
            if sl[s_] == s_: continue
            o = sl.index(s_); go(*c('.pz-piece', s_), .3); tap(); at(t + .45); go(*c('.pz-piece', o), .3); tap(); t += 1.15; at(t)
        M['solved'] = round(time.time() - t0, 2); go(280, 600, .6)
    elif slug.startswith('pixel'):
        go(*c('.pc-block'), .6)
        for t in (1.0, 2.4, 3.8, 5.2): at(t); tap(); M.setdefault('taps', []).append(round(time.time() - t0, 2))
        go(280, 610, .8)
    elif slug.startswith('cloth'):
        b = bx('.cu-cover'); x, y0 = b['x'] + b['width'] * .55, b['y'] + b['height'] * .85
        go(x + 70, y0 + 90, .2); go(x + 30, y0 - 120, 1.0); go(x, y0, .8); at(2.2); dn(); go(x, y0 - b['height'] * .2, .7); at(3.0); up(); M['shy'] = round(time.time() - t0, 2)
        at(4.4); go(x - 30, y0, .5); at(5.1); dn(); go(x - 30, y0 - b['height'] * .7, .8); up(); M['lift'] = round(time.time() - t0, 2)
        at(7.0); go(*c('.cu-cta'), .5); at(7.8); tap(); M['reserve'] = round(time.time() - t0, 2)
    elif slug.startswith('magnetic'):
        cx, cy = c('.mg-btn'); go(cx + 120, cy + 150, .2)
        for t, (dx, dy) in zip((1.2, 2.4, 3.6, 4.8), ((70, 40), (-80, -45), (90, 70), (-40, 60))): go(cx + dx, cy + dy, .9); at(t)
        cx, cy = c('.mg-btn'); go(cx + 4, cy + 2, .7); at(5.9); tap(); M['tap'] = round(time.time() - t0, 2); at(7.0); go(cx + 110, cy + 160, .8)
    elif slug.startswith('timing'):
        x, y = c('.tr-btn'); go(x + 40, y + 120, .2); go(x + 6, y + 4, .6); at(.8)
        pg.evaluate("window.__g = () => parseFloat(getComputedStyle(document.querySelector('.tr-hit')).getPropertyValue('--g') || getComputedStyle(document.querySelector('.tr-ring')).getPropertyValue('--g'))")
        for k in range(4):
            # wait for the ring to close (gap near zero), then tap
            for _ in range(200):
                g = pg.evaluate("(() => { const e=document.querySelector('.tr-ring'); for (const el of [e, e.parentElement, document.querySelector('.tr')]) { const v=getComputedStyle(el).getPropertyValue('--g'); if (v) return parseFloat(v); } return 99 })()")
                if g <= 2.5: break
                pg.wait_for_timeout(8)
            tap(); M.setdefault('taps', []).append(round(time.time() - t0, 2)); pg.wait_for_timeout(900)
        go(x + 60, y + 140, .6)
    elif slug.startswith('rube'):
        go(*c('#rgf-name'), .5); tap(); at(.7)
        for ch in 'Maya': pg.keyboard.type(ch); pg.wait_for_timeout(140)
        M['name'] = round(time.time() - t0, 2); at(3.0); go(*c('.rgf-chips label', 1), .5); tap(); M['chip'] = round(time.time() - t0, 2)
        at(5.4); go(*c('#rgf-topic'), .5); pg.select_option('#rgf-topic', 'Design'); M['topic'] = round(time.time() - t0, 2)
        at(9.6); go(*c('.rgf-btn'), .6); tap(); M['send'] = round(time.time() - t0, 2); go(280, 620, .6)
    elif slug.startswith('orbit'):
        def tp(i): go(*c('.orb-planet', i), .45); tap()
        go(*c('.orb-planet', 1), .2); at(.8); tp(3); M['grand'] = round(time.time() - t0, 2); at(3.0); tp(0); at(5.0); tp(2); M['gen'] = round(time.time() - t0, 2); at(7.2); tp(3)
    elif slug.startswith('awkward'):
        r = bx('.aw-range'); y = r['y'] + r['height'] / 2; th = 22
        X = lambda v: r['x'] + th / 2 + (r['width'] - th) * v / 4
        go(X(1), y, .5); at(1.0); dn(); at(4.3); go(X(3), y, .4); M['vhot'] = round(time.time() - t0, 2); at(6.3); go(X(4) + 6, y, .4); M['fire'] = round(time.time() - t0, 2)
        at(9.4); up()
    else:
        def chase(until):
            while time.time() - t0 < until: go(*c('.nb-btn'), .24); pg.wait_for_timeout(260)
        go(225, 545, 1.2); at(1.5); chase(5.2); ib = bx('#nb-email'); ex, ey = ib['x'] + ib['width'] * .88, ib['y'] + ib['height'] * .6; go(ex, ey, .3); tap()
        for ch in 'mia@': pg.keyboard.type(ch); pg.wait_for_timeout(150)
        at(7.0); M['home'] = round(time.time() - t0, 2)   # the address is valid from the letter after @, so the button comes home here
        for ch in 'example.com': pg.keyboard.type(ch); pg.wait_for_timeout(45)
        M['typed'] = round(time.time() - t0, 2); at(7.8); go(*c('.nb-btn'), .3); tap(); M['sent'] = round(time.time() - t0, 2)
        at(9.3); go(ex, ey, .25); tap()
        for _ in range(12): pg.keyboard.press('Backspace'); pg.wait_for_timeout(45)
        chase(11.9)
    at(DUR); cdp.send('Page.stopScreencast'); br.close(); return t0, M
with sync_playwright() as p: t0, M = main(p)
tmp = f"/tmp/rec7/{slug}"; shutil.rmtree(tmp, ignore_errors=True); os.makedirs(tmp)
fs = [(max(0, t - t0), d) for t, d in frames]; L = []
for i, (t, d) in enumerate(fs):
    f = f"{tmp}/{i:05d}.jpg"; open(f, 'wb').write(base64.b64decode(d)); L.append((0 if i == 0 else t, f))
with open(f"{tmp}/l.txt", 'w') as o:
    for i, (t, f) in enumerate(L): o.write(f"file '{f}'\nduration {max(.001, (L[i + 1][0] if i + 1 < len(L) else DUR) - t):.4f}\n")
    o.write(f"file '{L[-1][1]}'\n")
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{tmp}/l.txt', '-vf', f'fps=30,scale={VW}:{VH}', '-t', str(DUR), '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', out], check=True)
print('ok', slug, len(frames), 'frames', json.dumps(M))
