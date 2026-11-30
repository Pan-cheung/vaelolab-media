// Records the Free and Plus cards on plus.excalidraw.com/pricing at a phone viewport, each card scrolled into the middle of the screen (record.yml).
// Phone layout 360x640 CSS px at DPR 3; frames come from a CDP screencast so the clip is a sharp 1080x1920.
// The assembled screencast is written to raw.webm (mp4 content; ffmpeg probes it) so record.yml handles it as usual.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');
const { execFileSync } = require('child_process');
const out = process.argv[2] || 'rec-out';
fs.mkdirSync(path.join(out, 'frames'), { recursive: true });
const CURSOR = `
(() => {
  const add = () => {
    if (document.getElementById('rec-dot')) return;
    const d = document.createElement('div');
    d.id = 'rec-dot';
    d.style.cssText = 'position:fixed;z-index:2147483647;width:16px;height:16px;margin:-8px 0 0 -8px;border-radius:50%;background:rgba(244,217,108,.95);box-shadow:0 0 0 3px rgba(19,54,33,.55);pointer-events:none;left:300px;top:560px;transition:transform .12s;';
    document.documentElement.appendChild(d);
    addEventListener('mousemove', e => { d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; }, true);
    addEventListener('mousedown', () => { d.style.transform = 'scale(.7)'; }, true);
    addEventListener('mouseup', () => { d.style.transform = 'scale(1)'; }, true);
  };
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', add); else add();
})();`;

(async () => {
  const browser = await chromium.launch();
  const ctx = await browser.newContext({ viewport: { width: 360, height: 640 }, deviceScaleFactor: 3, isMobile: true, hasTouch: false,
    recordVideo: { dir: path.join(out, 'pw'), size: { width: 360, height: 640 } }, locale: 'en-US', acceptDownloads: true,
    userAgent: 'Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Mobile Safari/537.36' });
  await ctx.addInitScript(CURSOR);
  const page = await ctx.newPage();
  const cdp = await ctx.newCDPSession(page);
  const frames = []; let fi = 0;
  cdp.on('Page.screencastFrame', async ev => {
    const f = path.join(out, 'frames', `f${String(++fi).padStart(5, '0')}.jpg`);
    fs.writeFileSync(f, Buffer.from(ev.data, 'base64')); frames.push([f, ev.metadata.timestamp]);
    cdp.send('Page.screencastFrameAck', { sessionId: ev.sessionId }).catch(() => {});
  });
  const t0 = Date.now(); const marks = {};
  const mark = k => { marks[k] = +((Date.now() - t0) / 1000).toFixed(3); console.log(k, marks[k]); };
  let shot = 0;
  const snap = async k => { await page.screenshot({ path: path.join(out, `shot-${++shot}-${k}.png`) }).catch(() => {}); };
  let cx = 300, cy = 560;
  const glideTo = async (loc, steps = 20) => { const b = await loc.boundingBox().catch(() => null); if (!b) return null;
    const x = b.x + b.width / 2, y = b.y + b.height / 2; await page.mouse.move(x, y, { steps }); cx = x; cy = y; return b; };
  const tap = async (loc, k) => { try { await loc.scrollIntoViewIfNeeded({ timeout: 4000 }); await page.waitForTimeout(400); const b = await glideTo(loc); marks[k + '_box'] = b; await page.waitForTimeout(350); await loc.click({ timeout: 5000 }); mark(k); return true; } catch (e) { marks[k + '_err'] = String(e).slice(0, 200); return false; } };
  const sweep = async (loc, k) => { try { await loc.scrollIntoViewIfNeeded({ timeout: 4000 }); const b = await loc.boundingBox(); if (b) { marks[k + '_box'] = b; await page.mouse.move(b.x + 6, b.y + b.height / 2, { steps: 10 }); await page.mouse.move(b.x + b.width - 6, b.y + b.height / 2, { steps: 40 }); } mark(k); } catch (e) { marks[k + '_err'] = String(e).slice(0, 200); } };



  await page.goto('https://plus.excalidraw.com/pricing', { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(e => { marks.pricing_err = String(e).slice(0, 200); });
  await page.waitForTimeout(5000); for (const t of ['Accept all', 'Accept', 'Got it', 'OK']) { await page.getByRole('button', { name: t, exact: true }).first().click({ timeout: 800 }).catch(() => {}); }
  await page.evaluate(() => { const el = [...document.querySelectorAll('*')].find(e => e.childElementCount === 0 && e.textContent.trim() === 'Free forever'); if (el) window.scrollBy(0, el.getBoundingClientRect().top - 150); });
  await page.waitForTimeout(1500); await snap('free-card');
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 88, maxWidth: 1080, maxHeight: 1920, everyNthFrame: 1 });
  mark('start'); await page.mouse.move(300, 120, { steps: 6 }); await page.waitForTimeout(1500);
  await sweep(page.getByText('Free forever', { exact: false }).first(), 'free_forever'); await page.waitForTimeout(1500);
  await sweep(page.getByText('1 infinite scene', { exact: false }).first(), 'one_scene'); await page.waitForTimeout(2000); await snap('one-scene');
  await sweep(page.getByText('E2EE locally in your browser', { exact: false }).first(), 'e2ee'); await page.waitForTimeout(1500);
  await page.evaluate(() => { const el = [...document.querySelectorAll('*')].find(e => e.childElementCount === 0 && /a month per user/.test(e.textContent)); if (el) window.scrollTo({ top: window.scrollY + el.getBoundingClientRect().top - 160, behavior: 'smooth' }); });
  await page.waitForTimeout(2000); mark('plus');
  await sweep(page.getByText('a month per user', { exact: false }).first(), 'plus_price'); await page.waitForTimeout(1500);
  await sweep(page.getByText('Unlimited scenes and folders', { exact: false }).first(), 'unlimited'); await page.waitForTimeout(1000);
  await sweep(page.getByText('Securely saved on cloud', { exact: false }).first(), 'cloud'); await page.waitForTimeout(2000); await snap('plus');
  marks.positions = await page.evaluate(() => ['Free forever','1 infinite scene','a month per user','Securely saved on cloud','All prices in USD'].map(t => { const el = [...document.querySelectorAll('*')].find(e => e.childElementCount === 0 && e.textContent.includes(t)); return t + ':' + (el ? JSON.stringify(el.getBoundingClientRect()) : 'none'); }));
  await cdp.send('Page.stopScreencast').catch(() => {});
  mark('end');
  await page.screenshot({ path: path.join(out, 'last.png') });
  await ctx.close();
  // assemble the screencast frames by their real timestamps
  marks.frames = frames.length;
  let list = '';
  for (let i = 0; i < frames.length; i++) { const dur = i + 1 < frames.length ? Math.max(0.001, frames[i + 1][1] - frames[i][1]) : 1.0; list += `file '${path.resolve(frames[i][0])}'\nduration ${dur.toFixed(4)}\n`; }
  if (frames.length) list += `file '${path.resolve(frames[frames.length - 1][0])}'\n`;
  fs.writeFileSync(path.join(out, 'list.txt'), list);
  fs.writeFileSync(path.join(out, 'marks.json'), JSON.stringify(marks, null, 1));
  try { execFileSync('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', path.join(out, 'list.txt'), '-vf', 'scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x808080,fps=30', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-pix_fmt', 'yuv420p', '-f', 'mp4', path.join(out, 'raw.webm')]); }
  catch (e) { const v = fs.readdirSync(path.join(out, 'pw')).filter(f => f.endsWith('.webm')); fs.renameSync(path.join(out, 'pw', v[0]), path.join(out, 'raw.webm')); }
  await browser.close();
})();
