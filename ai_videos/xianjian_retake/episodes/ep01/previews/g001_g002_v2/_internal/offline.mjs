// Package the same React clock and controls used by AI Video. Everything stays local.
import { readFileSync, writeFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HERE = dirname(fileURLToPath(import.meta.url));
const repo = resolve(HERE, '../../../../../../..');
const ui = resolve(repo, 'projects/ai_video_management/apps/ui');
const load = createRequire(resolve(ui, 'package.json'));
const esbuild = load('esbuild');
const source = readFileSync(resolve(HERE, 'offline.tsx'), 'utf8');
const compiled = await esbuild.build({
  absWorkingDir: ui, stdin: { contents: source, resolveDir:ui, loader:'tsx' }, bundle: true,
  jsx: 'automatic', write: false, minify: true, outdir: resolve(HERE,'_bundle'),
  platform: 'browser', target: ['es2020'], define:{ 'process.env.NODE_ENV': '"production"' },
  plugins:[{ name:'embedded',setup(build) {
    build.onResolve({filter:/^\.\.\/api$/}, () => ({ path:'offline-media', namespace:'embedded' }));
    build.onLoad({filter:/.*/,namespace:'embedded'}, () => ({ contents:'export const mediaUrl = (path) => window.embedded[path]' }));
  }}],
});
const js = compiled.outputFiles.find(x=>x.path.endsWith('.js')).text;
const css = compiled.outputFiles.find(x=>x.path.endsWith('.css')).text;
const doc = JSON.parse(readFileSync(resolve(HERE,'../audio_preview.json'),'utf8'));
const take = doc.audioTracks.map(t=>t.path);
const paths = [...new Set([...take,...doc.items.flatMap(x=>x.frames.map(f=>f.image))])];
const media = {};
for(const path of paths){
  if (!path.startsWith('ai_videos/xianjian_retake/episodes/ep01/previews/g001_g002_v2/') || path.includes('..') || !/\.(m4a|webp)$/.test(path)) throw Error('unexpected media '+path);
  const file=readFileSync(resolve(repo,path));
  media[path] = file.toString('base64');
}
const notes={chapters:doc.chapters,count:paths.length-take.length,title:doc.title,tagline:doc.tagline,eyebrow:doc.eyebrow,duration:doc.duration,items:doc.items.map(({source,...item})=>item),cues:doc.cues,audio:doc.audio,audioTracks:doc.audioTracks};
const escapeJson = x => JSON.stringify(x).replaceAll('<','\\u003c');
const styles=readFileSync(resolve(HERE,'offline.css'),'utf8');
const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src blob:; media-src blob:; script-src 'unsafe-inline'; style-src 'unsafe-inline'; base-uri 'none'; object-src 'none'; connect-src 'none'">
<title>木头剑与五百文 · 余杭两场有声故事板</title><style>${css}\n${styles}</style></head>
<body><main id="root">正在载入本地试片…</main><script type="application/json" id="notes">${escapeJson(notes)}</script>
<script type="application/json" id="files">${escapeJson(media)}</script>
<script>${js.replace(/<\/script/gi,'<\\/script')}</script></body></html>`;
writeFileSync(resolve(HERE, 'offline.html'),html,'utf8');
console.log('Local archive',paths.length,'embedded media files,',html.length,'characters');
