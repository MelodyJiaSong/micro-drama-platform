const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const assert = require('node:assert/strict');
const ROOT = path.resolve(__dirname, '../../../../..');
const { chromium } = require(path.join(ROOT, 'projects/ai_video_management/apps/ui/node_modules/@playwright/test'));
const kit = JSON.parse(fs.readFileSync(path.join(ROOT, 'edu_videos/tansuo/t21_h_pylori/publishing/manual_en/package.json'), 'utf8'));
const downloads = path.join(__dirname, 'browser_downloads');
fs.mkdirSync(downloads, { recursive: true });
async function sha(file) {
  const hash = crypto.createHash('sha256');
  for await (const chunk of fs.createReadStream(file)) hash.update(chunk);
  return hash.digest('hex');
}
async function main() {
  const browser = await chromium.launch({ headless: true, executablePath: 'C:/Users/light/AppData/Local/ms-playwright/chromium-1228/chrome-win64/chrome.exe' });
  try {
    const context = await browser.newContext({ viewport: { width: 1440, height: 1000 }, acceptDownloads: true });
    await context.grantPermissions(['clipboard-read', 'clipboard-write'], { origin: 'http://127.0.0.1:5174' });
    const page = await context.newPage();
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.goto(kit.page_url);
    await page.getByRole('heading', { name: kit.name, exact: true }).waitFor();
    assert.equal(await page.getByRole('alert').count(), 0);
    for (const cover of kit.covers) {
      const img = page.getByAltText(`${cover.label}，${cover.ratio}`);
      await img.waitFor();
      await img.evaluate(async image => { await image.decode(); });
    }
    await page.screenshot({ path: path.join(__dirname, 'page_youtube.png') });
    const platforms = [];
    for (const platform of kit.platforms) {
      await page.getByRole('button', { name: platform.name, exact: true }).click();
      assert.equal(await page.getByRole('button', { name: platform.name, exact: true }).getAttribute('aria-pressed'), 'true');
      assert.equal(await page.getByLabel('标题', { exact: true }).inputValue(), platform.title);
      const complete = `${platform.description}\n\n${platform.topics.map(t => '#' + t).join(' ')}`;
      assert.equal(await page.getByLabel('完整简介与话题', { exact: true }).inputValue(), complete);
      await page.getByRole('button', { name: '复制完整简介与话题', exact: true }).click();
      assert.equal((await page.evaluate(() => navigator.clipboard.readText())).replace(/\r\n/g, '\n'), complete);
      const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('link', { name: '下载完整文案 TXT', exact: true }).click()]);
      const target = path.join(downloads, `publish_${platform.id}.txt`);
      await download.saveAs(target);
      const text = fs.readFileSync(target, 'utf8').replace(/\r\n/g, '\n');
      assert(text.includes(platform.title) && text.includes(complete));
      if (platform.id === 'youtube') assert(text.includes(kit.chapters));
      platforms.push({ platform: platform.id, selected: true, complete_clipboard_match: true, txt_download: true });
    }
    await page.getByRole('button', { name: 'TikTok', exact: true }).scrollIntoViewIfNeeded();
    await page.screenshot({ path: path.join(__dirname, 'page_tiktok.png') });
    const assets = [];
    for (const asset of [kit.video, ...kit.covers]) {
      const label = asset === kit.video ? '下载' + kit.video_label : '下载' + asset.label;
      const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('link', { name: label, exact: true }).click()]);
      const target = path.join(downloads, asset.filename);
      await download.saveAs(target);
      const digest = await sha(target);
      assert.equal(digest, asset.sha256);
      assets.push({ filename: asset.filename, bytes: fs.statSync(target).size, sha256: digest });
    }
    for (const item of kit.attachments) {
      const [download] = await Promise.all([page.waitForEvent('download'), page.getByRole('link', { name: item.label, exact: true }).click()]);
      const target = path.join(downloads, item.filename);
      await download.saveAs(target);
      assert.equal(fs.readFileSync(target, 'utf8').replace(/\r\n/g, '\n'), item.content.replace(/\r\n/g, '\n'));
    }
    const video = page.locator('video');
    await video.evaluate(async v => { v.muted = true; await v.play(); });
    await page.waitForFunction(() => document.querySelector('video').currentTime > .2);
    const playback = [];
    for (const point of [120, 227.05, 380]) {
      const state = await video.evaluate(async (v, point) => {
        v.pause();
        const seek = new Promise((resolve, reject) => {
          const timer = setTimeout(() => reject(new Error('seek timeout')), 15000);
          v.addEventListener('seeked', () => { clearTimeout(timer); resolve(); }, { once: true });
        });
        v.currentTime = point;
        await seek;
        return { requested: point, actual: v.currentTime, duration: v.duration, readyState: v.readyState, error: v.error?.message || null };
      }, point);
      assert(Math.abs(state.actual - point) < .1 && state.readyState >= 2 && !state.error);
      playback.push(state);
    }
    assert.equal(errors.length, 0, errors.join('\n'));
    const result = { mode: 'headless Chromium, fresh isolated context; no user browser controlled', browser: browser.version(), clipboard_comparison: 'complete text after Windows CRLF-to-LF normalization', platforms, assets, srt_download: true, images_decoded: 2, video_played_muted: true, playback, page_errors: errors, listening_review: 'not performed; muted functional playback only', uploaded: false, published: false };
    fs.writeFileSync(path.join(__dirname, 'browser_verification.json'), JSON.stringify(result, null, 2) + '\n');
    console.log(JSON.stringify(result));
  } finally { await browser.close(); }
}
main().catch(error => { console.error(error.stack); process.exitCode = 1; });
