# ASMR photo intro: puts the demo site on the phone in the photo, adds the headline, then zooms into the phone to match the first frame of the Reel.
# Usage: python3 intro.py <photo.png> <reel body.mp4> <out dir> [seconds]
import sys, subprocess, json, pathlib, numpy as np, cv2
from playwright.sync_api import sync_playwright
from PIL import Image, ImageDraw, ImageFont
P, BODY, O = sys.argv[1], sys.argv[2], pathlib.Path(sys.argv[3]); T = float(sys.argv[4]) if len(sys.argv) > 4 else 3.0
H = pathlib.Path(__file__).resolve().parent; FX = H.parent; O.mkdir(exist_ok=True, parents=True)
with sync_playwright() as p:      # the site as it looks at second 0, screen only
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--no-sandbox']); pg = b.new_page(viewport={'width': 1080, 'height': 1920}, device_scale_factor=2)
    pg.add_init_script('window.LOGO=' + json.dumps((FX / 'templates/logo-dark-animated.svg').read_text())); pg.goto('file:///tmp/w/ba.html'); pg.wait_for_timeout(400); pg.evaluate("seek(0);document.getElementById('dot').style.opacity=0;document.querySelector('.scr').style.borderRadius=0;document.getElementById('cap').style.display='none';document.querySelector('.ph').style.transform='translate(100px,60px) scale(1.72)'")
    pg.screenshot(path=str(O / 'site.png'), clip={'x': 100, 'y': 60, 'width': 390 * 1.72, 'height': 844 * 1.72}); b.close()
im = cv2.imread(P); h, w = im.shape[:2]; m = np.zeros((h + 2, w + 2), np.uint8)
cv2.floodFill(im.copy(), m, (279, 960), 255, (60,) * 3, (60,) * 3, 4 | cv2.FLOODFILL_MASK_ONLY | cv2.FLOODFILL_FIXED_RANGE | (255 << 8)); m = cv2.morphologyEx(m[1:-1, 1:-1], cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
ys, xs = np.where(m); y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max(); print('screen', x0, y0, x1, y1)
r = range(y0 + 45, y1 - 45, 5); L = np.polyfit(r, [np.where(m[y])[0].min() for y in r], 1); R = np.polyfit(r, [np.where(m[y])[0].max() for y in r], 1)
c = range(x0 + 50, x1 - 50, 3); U = np.polyfit(c, [np.where(m[:, x])[0].min() for x in c], 1); B = np.polyfit(c, [np.where(m[:, x])[0].max() for x in c], 1)
def X(v, q): y = (q[0] * v[1] + q[1]) / (1 - q[0] * v[0]); return [v[0] * y + v[1], y]
Q = np.float32([X(L, U), X(R, U), X(R, B), X(L, B)]); print(Q.round().tolist())
K = 4; big = cv2.resize(im, None, fx=K, fy=K, interpolation=cv2.INTER_LANCZOS4); site = cv2.imread(str(O / 'site.png')); sh, sw = site.shape[:2]   # 4x so the zoom stays sharp
warp = cv2.warpPerspective(site, cv2.getPerspectiveTransform(np.float32([[0, 0], [sw, 0], [sw, sh], [0, sh]]), (Q + [[-1, -1], [1, -1], [1, 1], [-1, 1]]).astype(np.float32) * K), (w * K, h * K), flags=cv2.INTER_AREA)
warp = cv2.convertScaleAbs(warp, alpha=.93); warp[:, :, 0] = (warp[:, :, 0] * .95).astype(np.uint8)       # settle it into the warm room light
a = cv2.GaussianBlur(cv2.resize(cv2.dilate(m, np.ones((3, 3), np.uint8)), (w * K, h * K), interpolation=cv2.INTER_CUBIC), (9, 9), 0).astype(np.float32)[..., None] / 255
big = (big * (1 - a) + warp * a).astype(np.uint8)
S = 1080 / w; TOP = 300      # the photo sits 300 px down; the dark ceiling continues above it
top = im[:6].mean(axis=(0, 1)); cx, cy = Q[:, 0].mean(), Q[:, 1].mean()
F = lambda s, ax: (lambda f: (f.set_variation_by_axes([ax]), f)[1])(ImageFont.truetype('/tmp/w/Jost.ttf', s))
ov = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(ov)
d.text((540, 290), 'Website makeover', font=F(98, 700), fill='#F2F3EF', anchor='mm'); d.text((540, 438), 'ASMR', font=F(212, 800), fill='#EBD269', anchor='mm')
ova = np.array(ov).astype(np.float32); ovrgb = ova[..., 2::-1]; ovm = ova[..., 3:] / 255
cap = Image.new('RGBA', (1080, 1920)); d = ImageDraw.Draw(cap); d.text((540, 604), "Come closer. Let's fix this website.", font=F(52, 500), fill='#F2F3EF', anchor='mm'); capa = np.array(cap).astype(np.float32)
body = cv2.VideoCapture(BODY); ok, first = body.read()
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '16', '-pix_fmt', 'yuv420p', str(O / 'intro.mp4')], stdin=subprocess.PIPE)
Z = T - .7; tw = 390 * 1.72 / (Q[1][0] - Q[0][0])      # zoom until the photo phone is as wide as the phone in the Reel
for i in range(round(T * 30)):
    t = i / 30; u = max(0, (t - Z) / .7); e = u * u * (3 - 2 * u); base = S * (1 + .035 * min(1, t / Z))
    s = np.exp(np.log(base) * (1 - e) + np.log(tw) * e); px0, py0 = 540 + (cx - w / 2) * base, TOP + 810 + (cy - h / 2) * base
    px, py = px0 + (540 - px0) * e, py0 + (330 + 422 * 1.72 - py0) * e
    M = np.float32([[s / K, 0, px - cx * s], [0, s / K, py - cy * s]])
    fr = cv2.warpAffine(big, M, (1080, 1920), flags=cv2.INTER_AREA if s / K < .6 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=tuple(top.tolist())).astype(np.float32)
    k = 1 - min(1, u * 2.5); fr = fr * (1 - ovm * k) + ovrgb * ovm * k; q = capa[..., 3:] / 255 * k; fr = fr * (1 - q) + capa[..., 2::-1] * q
    x = max(0, (u - .72) / .28); fr = fr * (1 - x) + first * x
    f8 = np.clip(fr, 0, 255).astype(np.uint8); ff.stdin.write(f8.tobytes())
    if i == 24: cv2.imwrite(str(O / 'cover.jpg'), f8, [1, 94])
ff.stdin.close(); ff.wait(); print('ok')
