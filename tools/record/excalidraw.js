// Records excalidraw.com (no account): a fictional cafe floor plan sketch, PNG export, then the free plan card on plus.excalidraw.com/pricing (record.yml).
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


  const drag = async (x1, y1, x2, y2, k, steps = 28) => { await page.mouse.move(x1, y1, { steps: 14 }); await page.waitForTimeout(250); await page.mouse.down(); await page.mouse.move(x2, y2, { steps }); await page.mouse.up(); cx = x2; cy = y2; mark(k); };
  const tool = async (names, k) => { for (const n of names) { const l = page.locator(n).first(); if (await l.isVisible().catch(() => false)) { const b = await glideTo(l, 16); marks[k + '_box'] = b; await page.waitForTimeout(300); await l.click({ timeout: 3000 }).catch(e => { marks[k + '_err'] = String(e).slice(0, 150); }); mark(k); return true; } } marks[k + '_missing'] = true; return false; };
  const typeAt = async (x, y, text, k) => { await page.mouse.move(x, y, { steps: 12 }); await page.waitForTimeout(200); await page.mouse.click(x, y); await page.waitForTimeout(350); await page.keyboard.type(text, { delay: 110 }); await page.waitForTimeout(300); await page.keyboard.press('Escape'); mark(k); };
  await page.goto('https://excalidraw.com/', { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(e => { marks.goto_err = String(e).slice(0, 200); });
  await page.waitForTimeout(7000);
  await snap('home');
  marks.home_text = (await page.evaluate(() => document.body.innerText).catch(() => '')).slice(0, 3000);
  marks.testids = await page.evaluate(() => [...document.querySelectorAll('[data-testid]')].map(e => e.getAttribute('data-testid') + ':' + Math.round(e.getBoundingClientRect().x) + ',' + Math.round(e.getBoundingClientRect().y)).slice(0, 120)).catch(() => []);
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 88, maxWidth: 1080, maxHeight: 1920, everyNthFrame: 1 });
  mark('start');
  await page.mouse.move(250, 330, { steps: 10 }); await page.waitForTimeout(1500);
  const RECT = ['[data-testid="toolbar-rectangle"]', 'label[title^="Rectangle"]', '[aria-label="Rectangle"]'];
  const TEXT = ['[data-testid="toolbar-text"]', 'label[title^="Text"]', '[aria-label="Text"]'];
  const ARROW = ['[data-testid="toolbar-arrow"]', 'label[title^="Arrow"]', '[aria-label="Arrow"]'];
  // room
  await tool(RECT, 'tool_rect1'); await page.waitForTimeout(300);
  await drag(40, 120, 320, 470, 'room', 40); await page.waitForTimeout(700); await snap('room');
  // counter
  await tool(RECT, 'tool_rect2'); await page.waitForTimeout(300);
  await drag(70, 150, 230, 205, 'counter', 30); await page.waitForTimeout(600);
  // labels
  await tool(TEXT, 'tool_text1'); await typeAt(85, 240, 'New counter', 'label_counter'); await page.waitForTimeout(500);
  await tool(TEXT, 'tool_text2'); await typeAt(150, 430, 'Door', 'label_door'); await page.waitForTimeout(500);
  await tool(TEXT, 'tool_text3'); await typeAt(230, 330, 'Fridge', 'label_fridge'); await page.waitForTimeout(500);
  // arrow from door to counter
  await tool(ARROW, 'tool_arrow'); await page.waitForTimeout(300);
  await drag(170, 415, 140, 265, 'arrow', 30); await page.waitForTimeout(400);
  await page.keyboard.press('Escape'); await page.mouse.click(340, 520).catch(() => {}); await page.waitForTimeout(1200);
  await snap('drawn'); mark('drawn');
  await page.mouse.move(200, 300, { steps: 20 }); await page.waitForTimeout(1200);
  // export
  await tool(['[data-testid="main-menu-trigger"]', 'button[aria-label="Menu"]', '.dropdown-menu-button'], 'menu'); await page.waitForTimeout(1200); await snap('menu');
  marks.menu_text = (await page.evaluate(() => document.body.innerText).catch(() => '')).slice(0, 2000);
  await tool(['[data-testid="image-export-button"]', 'button:has-text("Export image")'], 'export_image'); await page.waitForTimeout(2500); await snap('export');
  marks.export_text = (await page.evaluate(() => document.body.innerText).catch(() => '')).slice(0, 2000);
  try { const png = page.locator('button[aria-label="Export to PNG"], button:has-text("PNG")').first(); await glideTo(png, 18); await page.waitForTimeout(500);
    const [d] = await Promise.all([page.waitForEvent('download', { timeout: 15000 }).catch(() => null), png.click({ timeout: 5000 })]);
    mark('png'); if (d) { marks.dl_name = d.suggestedFilename(); const p = path.join(out, 'shot-91-export.png'); await d.saveAs(p).catch(() => {}); try { marks.dl_bytes = fs.statSync(p).size; } catch (e) {} } } catch (e) { marks.png_err = String(e).slice(0, 200); }
  await page.waitForTimeout(3000); await snap('after-png');
  await page.keyboard.press('Escape'); await page.waitForTimeout(1500); await snap('closed'); mark('closed');
  // pricing card: Free plan limits and the Plus price
  await page.goto('https://plus.excalidraw.com/pricing', { waitUntil: 'domcontentloaded', timeout: 60000 }).catch(e => { marks.pricing_err = String(e).slice(0, 200); });
  await page.waitForTimeout(4000); for (const t of ['Accept all', 'Accept', 'Got it', 'OK']) { await page.getByRole('button', { name: t, exact: true }).first().click({ timeout: 800 }).catch(() => {}); }
  mark('pricing'); await snap('pricing');
  await sweep(page.getByText('Free forever', { exact: false }).first(), 'free_forever'); await page.waitForTimeout(1500);
  await sweep(page.getByText('1 infinite scene', { exact: false }).first(), 'one_scene'); await page.waitForTimeout(2500); await snap('one-scene');
  await sweep(page.getByText('Securely saved on cloud', { exact: false }).first(), 'cloud'); await page.waitForTimeout(2000); await snap('cloud');
  await sweep(page.getByText('a month per user', { exact: false }).first(), 'plus_price'); await page.waitForTimeout(2500); await snap('plus-price');
  marks.pricing_text = (await page.evaluate(() => document.body.innerText).catch(() => '')).slice(0, 8000);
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
