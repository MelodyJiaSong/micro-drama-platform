import fs from 'node:fs';
import path from 'node:path';
import {createHash} from 'node:crypto';
import assert from 'node:assert/strict';
import {createRequire} from 'node:module';
const root=process.cwd();
const {chromium}=createRequire(path.resolve('projects/ai_video_management/apps/ui/package.json'))('playwright');
const [port="8766",mode="smoke",folder=".audit/adhoc_agents/2026-12-30/xianjian_retake-20261230-103307"]=process.argv.slice(2);
const site="http://127.0.0.1:"+port;
const base="ai_videos/xianjian_retake/episodes/ep01/previews/";
const main=base+"ep05_shilipo_temple_v2",solo=base+"ep05_temple_lesson_30";
const hash=file=>createHash('sha256').update(fs.readFileSync(file)).digest('hex');
const note=where=>JSON.parse(fs.readFileSync(where+'/preview.json','utf8'));
const url=where=>site+"/episode-preview?path="+where;
const capture=(p,name)=>p.screenshot({path:folder+'/'+name+'-'+port+'.jpg',quality:84,timeout:90000});
const browser=await chromium.launch({channel:process.env.PLAYWRIGHT_CHANNEL||'chrome',headless:true,args:['--mute-audio','--disable-background-timer-throttling']});
const ctx=await browser.newContext({viewport:{width:1500,height:970},acceptDownloads:true});
const page=await ctx.newPage();
page.setDefaultTimeout(60000);
const report={site,mode,loadErrors:[],pageErrors:[]};
page.on("response",r=>{ if(r.status()>=400) report.loadErrors.push([r.status(),r.url().slice(0,170)]);});
page.on("pageerror",err=>report.pageErrors.push(err.message.slice(0,300)));
const go=async target=>{let r=await page.goto(target,{waitUntil:'domcontentloaded',timeout:90000});assert(r.ok());await page.locator('nav.sidebar').waitFor();};
const probe=()=>page.evaluate(()=>({url:location.href,main:document.querySelector("main")?.innerText.slice(0,360),selected:[...document.querySelectorAll("nav.sidebar .selected, nav.sidebar [aria-current=page], nav.sidebar [aria-selected=true]")].map(n=>n.textContent.slice(0,100)).slice(-5), end:document.querySelector("nav.sidebar")?.innerText.split("\n").filter(t=>/御剑|仙剑|山神|影视/.test(t)).slice(-14), tags:document.querySelector('.ep-links')?.innerText, width:document.body.scrollWidth,videos:[...document.querySelectorAll('.ep-player video')].map(v=>[v.currentTime,v.duration,v.readyState,v.videoWidth,v.videoHeight,v.error?.code])}));
async function smoke(){
for(let [name,dest] of [['intro',main],['focus',solo],['seed',main+'&view=seedance&scene=s6&shot=st5']]){
 await go(url(dest));
 try{await page.waitForFunction(()=>document.querySelector('.ep-player video')?.readyState>=1,null,{timeout:35000})}catch{}
 let res=await probe();console.log(res);report[name]=res;
 await capture(page,name);
 if(!res.videos.length || !res.videos[0][3])break;
}}
const video=page.locator(".ep-player video");
const state=()=>video.evaluate(v=>({t:v.currentTime,len:v.duration,w:v.videoWidth,h:v.videoHeight,rate:v.playbackRate,volume:v.volume,layer:v.dataset.layer,paused:v.paused,src:new URL(v.currentSrc).searchParams.get("path"),end:v.ended,err:v.error?.code,frames:v.getVideoPlaybackQuality().totalVideoFrames,missed:v.getVideoPlaybackQuality().droppedVideoFrames}));
const mount=async where=>{
 const data=note(where.split('&')[0]);
 await go(url(where));
 await page.waitForFunction(()=>{const v=document.querySelector(".ep-player video");return v?.readyState>=2&&!v.seeking;},null,{timeout:100000});
 await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
 const st=await state();
 assert.equal(st.src,data.pairedPreview.path);assert.equal(st.w,2560);assert.equal(st.h,720);assert(Math.abs(st.len-data.duration)<.01);
 assert.equal(await page.locator(".ep-seg").count(),data.items.length);assert.equal(await page.locator("nav.sidebar").count(),1);
 assert.equal(await page.locator(".ep-links a[download]").count(),2);
 return data;
};
const active=()=>page.locator('.ep-seg').evaluateAll(ns=>ns.findIndex(n=>n.classList.contains('ep-on')));
async function onePass(where,key){
 const data=await mount(where);
 await capture(page,key+'-ready');
 await page.locator('.ep-player video').scrollIntoViewIfNeeded();
 await video.evaluate(async v=>{
  window.reelLog={events:[],seen:[],frames:[]}; const L=window.reelLog;
  for (let name of ['waiting','playing','pause','ended','error','stalled','seeking'])v.addEventListener(name,()=>L.events.push([name,v.currentTime]));
  const log=()=>{const n=[...document.querySelectorAll('.ep-seg')].findIndex(el=>el.getAttribute('aria-current')==='step');if(L.seen.at(-1)?.[0]!==n)L.seen.push([n,v.currentTime,document.querySelector('.ep-now-id')?.innerText])};
  const watch=new MutationObserver(log);watch.observe(document.querySelector('.ep-timeline'),{subtree:true,attributes:true,attributeFilter:['aria-current']});
  const check=(_,md)=>{if(md.mediaTime>(L.frames.at(-1)?.[0]??-1)+1) L.frames.push([md.mediaTime,md.presentedFrames]);if(!v.ended)v.requestVideoFrameCallback(check)};
  log();v.requestVideoFrameCallback(check);v.volume=.7;await v.play();
 });
 for(let t of (where===solo?[1.1,7.8,13.5,17.3,21.85,24.4,27.1,29.3]:[2.5,31.5,68,104,124])){
  await page.waitForFunction(t=>document.querySelector('.ep-player video').currentTime>=t,t,{timeout:100000});
  await capture(page,key+'-'+Math.floor(t));
 }
 await page.waitForFunction(()=>document.querySelector('.ep-player video').ended,null,{timeout:240000});
 let row={...await state(),...await page.evaluate(()=>window.reelLog)};
 report[key]=row; console.log(key,row.seen.length,row.t,row.frames.at(-1),row.missed,row.events.slice(-5));
 assert.equal(row.err,undefined);assert.equal(row.layer,'review');assert.equal(row.rate,1);
 assert.deepEqual(row.seen.map(r=>r[0]),data.items.map((_,i)=>i));assert(!row.events.some(e=>['error','seeking'].includes(e[0])));
}
async function through(){await onePass(solo,'take');await onePass(main,'full');}
const textAsset=p=>fs.readFileSync(p,'utf8');
const navi=button=>page.locator('.sd-switch').getByRole('button',{name:button,exact:true});
async function afterSeek(){
 await page.waitForFunction(()=>{const v=document.querySelector(".ep-player video");return v?.readyState>=2&&!v.seeking;},null,{timeout:90000});
 await page.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(()=>resolve()))));
}
const pause=()=>video.evaluate(v=>v.pause());
const play=()=>video.evaluate(async v=>await v.play());
const seek=async t=>{await video.evaluate((v,t)=>{v.pause();v.currentTime=t;},t); await afterSeek();};
const focusTag=async i=>{
 await page.waitForFunction(i=>[...document.querySelectorAll('.ep-seg')].findIndex(n=>n.getAttribute('aria-current')==='step')===i,i);
 assert.equal(await active(),i);assert.equal(await page.locator(".ep-shot.ep-on").count(),1);
};
async function switchTest(){
 const data=await mount(main+'&view=seedance&scene=s6&shot=st5');
 const row=data.items[13];assert.equal(await active(),13);
 assert(Math.abs((await state()).t-row.t-.05)<.02);
 const g=data.seedance.groups[13];
 assert.equal(await page.locator('aside .sd-select select').first().inputValue(),g.id);
 assert.equal(await page.locator('aside .sd-line').textContent(),g.shots[0].text);
 await capture(page,'hero-seedance');await seek(row.t+17.5);
 const handle=await video.elementHandle();
 await video.evaluate(v=>{v.volume=.4375;v.playbackRate=1.25;});
 let tests=[];
 for(let playing of [false,true]){
  await seek(row.t+17.5);
  if(playing)await play();
  for(let name of ['电影预演','几何走位','Seedance 镜头与参考','几何走位','电影预演','Seedance 镜头与参考']){
   const b=await state();await navi(name).click();
   const a=await state();
   assert(await handle.evaluate(n=>n===document.querySelector('.ep-player video')));
   assert.equal(a.paused,!playing);assert.equal(a.rate,1.25);assert.equal(a.volume,.4375);
   assert.equal(a.layer,name==='几何走位'?'geometry':'review');
   assert(a.t>=b.t-.01&&a.t-b.t<(playing?5:.001));
   assert.equal(await active(),13);tests.push([name,a.paused,a.t]);
   if(!playing)await capture(page,'paused-'+a.layer+(name.startsWith('Seedance')?'-seed':''));
  }
 }
 await pause();report.switches=tests;console.log('switches',tests.length);
 const list=page.locator('aside .sd-files:not(.sd-local) button');assert.equal(await list.count(),9);
 for(let i of [0,3,4,7,8]){
  if(i===0)await play();
  await list.nth(i).click();
  const dialog=page.locator('dialog.sd-file[open]');await dialog.waitFor();assert((await state()).paused);
  const asset=g.inputs[i],type=asset.kind==='image'?'img':asset.kind;
  const m=dialog.locator(type);
  await m.waitFor();
  if(type==='img')await m.evaluate(el=>el.decode());
  else{await m.evaluate(async el=>{el.muted=true;await el.play()});await page.waitForFunction(()=>document.querySelector('dialog video,dialog audio')?.currentTime>.05);}
  const detail=dialog.locator('details');await detail.locator('summary').click();
  const txt=await detail.innerText();assert(txt.includes(asset.sha256)&&txt.includes(asset.path));
  if(i===7||i===3)await capture(page,"inspect-"+type);
  await dialog.getByRole('button',{name:'关闭'}).click();
  if(i===0){await page.waitForFunction(()=>!document.querySelector('.ep-player video').paused);await pause();}
 }
 report.modal=5;
 await video.evaluate(v=>v.playbackRate=1);
 const select=page.locator('aside .sd-select select').first();
 let steps=[];
 for(let i of [0,1,4,6,9,12,13,14,17,19,0]){
   await select.selectOption(data.seedance.groups[i].id);await focusTag(i);await pause();await afterSeek();
   const st=await state();
   assert(st.t>=data.items[i].t&&st.t<data.items[i].end);steps.push([i,st.t]);
 }
 report.steps=steps;
 await navi('电影预演').click();
 let times=[];
 for(let [i,it] of data.items.entries()){
   await page.locator('.ep-seg').nth(i).click();await focusTag(i);await pause();await afterSeek();
   let v=await state();assert(v.t>=it.t&&v.t<it.end);
   assert((await page.locator('.ep-now-id').innerText()).includes(it.chapter.toUpperCase()+' · '+it.shot));
   await seek(it.end-.065);await focusTag(i);times.push([i,v.t,it.end-.065]);
 }
 report.timeline=times;
 await seek(.002);await focusTag(0);await seek(126.24);await focusTag(19);
 await seek(row.t+2);await focusTag(13);
 console.log('timeline',times.length,'groups',steps.length);
 await page.locator('.ep-links a').filter({hasText:'实机与联演并排看'}).click();
 let dual=page.locator("main video").first();await dual.waitFor();
 await dual.evaluate(async v=>{v.muted=true;await v.play()});await page.waitForFunction(()=>document.querySelector('main video')?.currentTime>.1);
 let dur=await dual.evaluate(v=>{v.pause();v.currentTime=17.25;return [v.duration,v.videoWidth,v.videoHeight,new URL(v.currentSrc).searchParams.get('path')]});
 assert.deepEqual(dur,[30,2112,816,solo+'/teach_dual.mp4']);
 await page.waitForFunction(()=>!document.querySelector('main video').seeking);await capture(page,'actual-dual');
 report.dual=dur;
}
async function frameTest(){
 let data=await mount(solo);
 let targets=data.items[0].actionFrames;
 const grid=page.locator('.ep-action-frames button');assert.equal(await grid.count(),34);
 const clicks=[];
 for(let [i,frame] of targets.entries()){
  await grid.nth(i).click();await afterSeek();const v=await state();
  assert(v.paused);assert(Math.abs(frame.previewTime-v.t)<.002);
  const el=grid.nth(i).locator('img');
  await el.evaluate(el=>el.decode());assert.equal(new URL(await el.getAttribute('src'),site).searchParams.get('path'),frame.image);
  clicks.push([frame.label,frame.sourceMs,v.t,1+Math.floor(24*v.t)]);
  if(i===6||i===28||i===30){
    await video.scrollIntoViewIfNeeded();await capture(page,'actual-point-'+i)
  }
 }
 await page.locator('.ep-action').evaluate(el=>el.scrollIntoView({block:'center'}));await capture(page,'actions');
 report.frames=clicks;
 assert.equal(await page.locator('.ep-notes div').nth(1).locator('li').count(),5); console.log('anchors',clicks.length);
}
async function inputsTest(where){
 await ctx.grantPermissions(['clipboard-read','clipboard-write'],{origin:site});
 const data=await mount(where+'&view=inputs');const groups=data.seedance.groups;
 assert.equal(await page.locator('.sd-shot').count(),groups.length);
 assert.equal(await page.locator('.sd-list [role=alert]').count(),0);
 const result=[],refs=new Map();
 for(let [i,g] of groups.entries()){
  const block=page.locator('.sd-shot').nth(i),head=block.locator('.sd-prompt');
  const texts=await head.locator('.sd-text p').allTextContents(),expected=textAsset(g.promptPath);
  assert.equal(texts.join('\n'),expected);assert.equal(hash(g.promptPath),g.promptSha256);
  await head.locator('.sd-tools button').first().click();
  await head.getByText('已复制',{exact:true}).waitFor();
  const copied=await page.evaluate(()=>navigator.clipboard.readText());
  assert.equal(copied.replace(/\r\n/g,'\n'),expected);
  const promise=page.waitForEvent("download");
  await head.getByRole('button',{name:"下载 TXT"}).click();let download=await promise;
  assert.equal(download.suggestedFilename(),g.id+'-prompt.txt');assert.equal(hash(await download.path()),g.promptSha256);
  const cards=await block.locator('.sd-input-grid article').evaluateAll(nodes=>nodes.map(n=>({name:n.querySelector("b").innerText,role:n.querySelector('small').innerText,href:n.querySelector("a").href})));
  assert.equal(cards.length,g.inputs.length);
  for(let [idx,card] of cards.entries()){
   const f=g.inputs[idx];
   assert.equal(card.name,f.tag+' · '+f.name);assert.equal(card.role,f.role);
   const loc=new URL(card.href);assert.equal(loc.searchParams.get('path'),f.path);
   assert.equal(loc.origin,site);assert.equal(loc.searchParams.get("v"),String(parseInt(f.sha256.slice(0,12),16)));
   refs.set(f.path,{uri:card.href,sha256:f.sha256,size:f.bytes});
  }
  if(i===13||where===solo){
   await block.evaluate(el=>el.scrollIntoView({block:'start'}));
   await block.locator('.sd-input-grid img').first().evaluate(el=>el.decode());await capture(page,'actual-inputs')
  }
  result.push([g.id,cards.length,g.promptSha256]);console.log('text & order',g.id,cards.length);
 }
 const key=where===solo?'solo':'main';
 report[key]={groups:result,verifiedRefs:[]};
 assert.equal(refs.size,where===solo?9:74);
 for(let [file,r] of refs.entries()){
   const ok=await ctx.request.get(r.uri,{timeout:150000});assert(ok.ok(),file);
   const bytes=await ok.body();
   assert.equal(bytes.length,r.size);assert.equal(createHash('sha256').update(bytes).digest('hex'),r.sha256);
   await ok.dispose();report[key].verifiedRefs.push(file)
 }
 console.log('HTTP all bytes',refs.size);
 const zips=page.locator('.ep-links a[download]');report[key].zips=[];
 for(let k=0;k<2;k++){
  const dl=page.waitForEvent("download",{timeout:150000});await zips.nth(k).click();let obj=await dl;
  const file=where+'/'+obj.suggestedFilename();
  assert.equal(hash(await obj.path()),hash(file));report[key].zips.push([file,hash(file)])
 }
 assert.equal(await page.evaluate(()=>document.body.scrollWidth<=innerWidth),true);
}
try{
 switch (mode){
 case 'play':await through();break;
 case 'switch':await switchTest();break;
 case 'frames':await frameTest();break;
 case 'inputs':await inputsTest(solo);await inputsTest(main);break;
 case 'all':await switchTest();await frameTest();await inputsTest(solo);await inputsTest(main);await through();break;
 default:await smoke();break;
 }
 assert.equal(report.pageErrors.length,0);
 assert.equal(report.loadErrors.length,0);
 }catch(e){report.failure=e.stack;try{console.log(await probe());await capture(page,'fail-'+mode)}catch{};process.exitCode=1;}
 finally {console.log(JSON.stringify(report).slice(0,1200));fs.writeFileSync(folder+'/web-'+mode+'-'+port+'.json',JSON.stringify(report,null,2)); await browser.close();}
