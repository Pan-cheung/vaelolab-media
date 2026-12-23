# Films the snow globe Lab demo frame by frame at 1080x1920 (virtual clock, so no dropped frames).
# Usage: python3 film_globe.py <vaelolab repo> <out.mp4> <seconds>
import sys, subprocess, math
from playwright.sync_api import sync_playwright
REPO, OUT, DUR = sys.argv[1], sys.argv[2], float(sys.argv[3]); D = REPO + '/content/lab/snow-globe-hours/'
r = lambda f: open(D + f).read()
FONT = REPO + '/fonts/jost-latin-wght-normal.woff2'
CSS = """@font-face{font-family:Jost;src:url(file://%s);font-weight:100 900}
*{box-sizing:border-box}html,body{margin:0;width:1080px;height:1920px;overflow:hidden}
body{font-family:Jost,sans-serif;background:radial-gradient(820px 1000px at 540px 1020px,#6aa684 0,#2b6547 48%%,#0f2f1d 100%%)}
.sg{position:absolute;inset:0;max-width:none;display:block}
.sg-globe{position:absolute;left:50px;top:345px;width:980px;height:980px}.sg-shake{display:none}
.sg-hours{position:absolute;left:150px;top:1318px;width:780px;max-width:none;background:#fbfbf8;border-radius:30px;padding:22px 44px 18px;box-shadow:0 18px 50px rgba(0,0,0,.35)}
.sg-hours *{font-family:Jost,sans-serif}.sg-hours .sg-title{font-size:44px;font-weight:800;margin-bottom:6px}
.sg-hours dt,.sg-hours dd{font-size:37px}.sg-hours dl>div{padding:7px 2px}
#dot{position:absolute;width:76px;height:76px;margin:-38px 0 0 -38px;border-radius:50%%;background:rgba(235,210,105,.75);border:5px solid rgba(16,26,20,.5);opacity:0;pointer-events:none}""" % FONT
CLOCK = """window.__t=0;window.__q=[];performance.now=()=>window.__t;window.requestAnimationFrame=f=>window.__q.push(f);
window.__tick=ms=>{window.__t+=ms;const q=window.__q;window.__q=[];q.forEach(f=>f(window.__t))};
(()=>{let k=77;Math.random=()=>{k=(k*16807)%2147483647;return (k-1)/2147483646}})()"""
open('/tmp/globe_film.html', 'w').write('<!doctype html><meta charset="utf-8"><style>' + r('demo.css') + CSS + '</style>' + r('demo.html') + '<div id="dot"></div><script>' + r('demo.js') + '</script>')
SHAKES = [(-1.3, .55), (3.1, 4.35), (12.7, 14.0)]            # when the hand drags the globe
FAST = [(.6, 2.3, 2.5), (4.55, 7.0, 2.3)]                    # the snow settles faster than in real life here
CX, CY = 540, 800
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-c:v', 'mjpeg', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox'])
    pg = b.new_page(viewport={'width': 1080, 'height': 1920}); pg.add_init_script(CLOCK); pg.on('pageerror', lambda e: print('ERR', e))
    pg.goto('file:///tmp/globe_film.html'); pg.wait_for_timeout(500); down = False
    for i in range(round(-1.3 * 30), round(DUR * 30)):
        t = i / 30; sh = next(((a, z) for a, z in SHAKES if a <= t < z), None)
        near = next(((a, z) for a, z in SHAKES if a - .45 <= t < z + .3), None)
        x = CX + (78 * math.sin((t - sh[0]) * 19) if sh else 0)
        if sh and not down: pg.mouse.move(CX, CY); pg.mouse.down(); down = True
        if down: pg.mouse.move(x, CY)
        if down and not sh: pg.mouse.up(); down = False
        o = 0 if not near else min(1, (t - near[0] + .45) / .25, (near[1] + .3 - t) / .25); y = CY + (0 if sh else (max(0, near[0] - t) * 500 if near and t < near[0] else 0))
        n = next((f for a, z, f in FAST if a <= t < z), 1); k = max(1, round(n))
        pg.evaluate("([ms,k,x,y,o,s])=>{for(let i=0;i<k;i++)window.__tick(ms);const d=document.getElementById('dot');d.style.left=x+'px';d.style.top=y+'px';d.style.opacity=o;d.style.transform='scale('+s+')'}", [1000 / 30 * n / k, k, x, y, o, .82 if sh else 1])
        if i >= 0: ff.stdin.write(pg.screenshot(type='jpeg', quality=94))
    b.close()
ff.stdin.close(); ff.wait(); print('ok')
