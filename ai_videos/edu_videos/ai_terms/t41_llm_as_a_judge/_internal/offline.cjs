// Bundle the management player's real scene / shot view and the existing recordings.
// From the repository root: node edu_videos/ai_terms/t41_llm_as_a_judge/_internal/offline.cjs
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const topic = path.resolve(__dirname, '..');
const root = path.resolve(topic, '../../..');
const ui = path.join(root, 'projects/ai_video_management/apps/ui');
const esbuild = require(require.resolve('esbuild', { paths: [ui] }));
const read = file => fs.readFileSync(file, 'utf8');
const meta = {}, assets = {};
const inputs = JSON.parse(read(path.join(topic, 'production_checklist.json'))).inputs;
for (const lang of ['zh', 'en']) {
  const name = lang === 'zh' ? 'audio_preview.json' : 'audio_preview.en.json';
  const data = meta[lang] = JSON.parse(read(path.join(topic, name)));
  for (const file of [data.audio, ...data.items.map(i => i.image)]) {
    const resolved = fs.realpathSync(path.join(root, file));
    if (!resolved.startsWith(topic + path.sep) || !/\.(png|m4a)$/.test(file)) throw Error(file);
    const bytes = fs.readFileSync(resolved);
    if (crypto.createHash('sha256').update(bytes).digest('hex') !== inputs[file]) throw Error(file);
    assets[file] = bytes.toString('base64');
  }
}
const entry = `
import { createRoot } from 'react-dom/client';
import { HashRouter, useSearchParams } from 'react-router-dom';
import { EpisodeFilmPreview } from './src/components/EpisodeFilmPreview';
function Offline() {
  const [params] = useSearchParams();
  const lang = params.get('lang') === 'en' ? 'en' : 'zh';
  return <EpisodeFilmPreview key={lang} lang={lang} audio path="edu_videos/ai_terms/t41_llm_as_a_judge"
    dramaPath="edu_videos/ai_terms" episode="t41_llm_as_a_judge" notes={window.manifests[lang]} revision={0}/>;
}
createRoot(document.getElementById('app')).render(<HashRouter><Offline/></HashRouter>);`;
async function main() {
  const {outputFiles} = await esbuild.build({
    stdin: {contents:entry, loader:'tsx', resolveDir:ui}, write:false, bundle:true,
    minify:true, jsx:'automatic', define:{'process.env.NODE_ENV':'"production"'},
    plugins:[{name:'offline-media',setup(build) {
      build.onResolve({filter:/^\.\.\/api$/}, () => ({path:'media',namespace:'offline'}));
      build.onLoad({filter:/.*/,namespace:'offline'}, () => ({contents:`
        const urls = new Map();
        export function mediaUrl(file) {
          if (!urls.has(file)) {
            const binary = atob(window.assets[file]);
            const bytes = new Uint8Array(binary.length);
            for(let i=0;i<bytes.length;i++) bytes[i]=binary.charCodeAt(i);
            const type = file.endsWith('.png') ? 'image/png' : 'audio/mp4';
            urls.set(file, URL.createObjectURL(new Blob([bytes],{type})));
            delete window.assets[file];
          }
          return urls.get(file);
        }`}));
    }}]
  });
  const css = read(path.join(ui,'src/components/EpisodePreviewPage.css'));
  const html = `<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
  <title>LLM as a Judge · 大模型当裁判 · 离线试听</title><style>
  :root{--text:#16304b;--text-muted:#516a80;--bg:#f6f9fb;--border:#d4dfe9;--accent:#075e9a;--bg-panel:white;--bg-sidebar:#edf3f7;--bg-active:#dceefd}
  body{margin:0;background:var(--bg);font:16px/1.5 system-ui,sans-serif}*{box-sizing:border-box}
  ${css}
  .ep-links{display:none}.ep-page{max-width:1080px}.ep-hero{display:grid;grid-template-columns:1fr auto;align-items:center}
  .ep-eyebrow,.ep-tagline{grid-column:1/-1}.ep-stats{grid-column:1/-1}.ep-hero h1{font-size:clamp(19px,3vw,28px)}
  .ep-audio-frame{max-height:54vh}@media(max-width:620px){.ep-hero{display:block}.ep-audio-stage .ep-audio-frame .ep-audio-cue{width:94%;max-width:94%;padding:2px 4px;line-height:1.2;bottom:2%;font-size:clamp(11px,3.3vw,15px);text-wrap:balance}}
  </style><body><div id="app"></div><script>
  window.manifests=${JSON.stringify(meta).replace(/</g,'\\u003c')};
  window.assets=${JSON.stringify(assets)};
  ${outputFiles[0].text}</script></body></html>`;
  const dest = path.join(topic,'renders/LLM-as-a-Judge.html');
  fs.writeFileSync(dest,html);
  console.log(dest,fs.statSync(dest).size);
}
main().catch(e=>{console.error(e);process.exitCode=1});
