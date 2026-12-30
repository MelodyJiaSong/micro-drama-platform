console.log('initializing')
const timer=setInterval(()=>console.log('waiting',new Date()),30000)
const fs=require('fs'), path=require('path'), crypto=require('crypto'), {chromium}=require('playwright')
const d=process.env.TRIAL_BASE, root=path.dirname(path.dirname(d)), instance=d.endsWith('cutwell01')?'shuiyue_cut':'shuiyue', kit=JSON.parse(fs.readFileSync(path.join(root,'kits','v2',instance+'_clearwell.json'),'utf-8'))
const file=n=>path.join(d,n), write=(n,o)=>fs.writeFileSync(file(n),JSON.stringify(o,null,2)+'\n'), log=console.log
const origin='http://127.0.0.1:8766', home=origin+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
const pause=ms=>new Promise(r=>setTimeout(r,ms))
const stamp=()=> new Date().toISOString()
async function visit(callback){
log('pw start',process.version,stamp());const browser=await chromium.launch({timeout:120000,headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',downloadsPath:d,chromiumSandbox:true,args:['--disable-background-networking','--disable-sync','--disable-component-update','--disable-extensions','--no-first-run','--disable-breakpad','--no-default-browser-check','--disable-client-side-phishing-detection','--disable-features=OptimizationHints,MediaRouter,AutofillServerCommunication','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--disable-gpu','--disable-dev-shm-usage','--renderer-process-limit=2','--disk-cache-size=20000000']})
log('browser',browser.version());try{
 const ctx=await browser.newContext({viewport:{width:1600,height:1040},deviceScaleFactor:1,acceptDownloads:true,locale:'zh-CN',serviceWorkers:'block'})
 const events=[],drops=[],errors=[]
 await ctx.route('**/*',async r=>{
 const url=r.request().url(),u=new URL(url)
 if(!['data:','blob:'].includes(u.protocol) && (u.origin!==origin || !['GET','HEAD'].includes(r.request().method()) || /\.(mp4|webm|mov|wav|mp3)(?:$|\?)/i.test(url) || /\/(?:shot|unity)(?:\/|$)/i.test(u.pathname))){drops.push(u.origin+u.pathname);return r.abort()}
 return r.continue()})
 ctx.on('response',r=>{if(r.url().startsWith(origin))events.push({at:stamp(),url:r.url(),code:r.status(),type:r.headers()['content-type']})})
 const page=await ctx.newPage()
 page.on('pageerror',e=>errors.push(String(e)))
 page.setDefaultTimeout(180000); page.setDefaultNavigationTimeout(240000)
 const summary=async p=>p.evaluate(()=>({url:location.href,title:document.title,text:document.body.innerText.slice(0,22000), elements:[...document.querySelectorAll('a,button,img,summary,select,[role="button"],[data-asset-id]')].filter(n=>n.getClientRects().length>0).map(n=>[n.tagName,n.className,n.textContent.trim().slice(0,100)||n.alt||'',n.title,n.href||n.getAttribute('src')||'',n.getAttribute('data-id')||'',n.naturalWidth||0])}))
 await callback({page,ctx,summary,events,drops,errors})
}finally{await browser.close()}}
visit(async({page,ctx,summary,events,drops,errors})=>{
 const p2=await ctx.newPage();p2.setDefaultTimeout(240000)
 const get=async(p,u,n)=>{try{
   log('opening',n,stamp());const start=Date.now();const resp=await p.goto(u,{waitUntil:'domcontentloaded',timeout:240000});log('http',n,resp.status())
   let prev=-1,stable=0
   for(let i=0;i<120;i++){
     await pause(1900)
     const stat=await p.evaluate(()=>[document.body.innerText.length,document.images.length,[...document.images].filter(x=>x.complete&&x.naturalWidth).length])
     if(stat[0]>450&&stat[0]===prev&&stat[1]>=1)stable++;else stable=0
     if(!(i%10)) log(n,stat)
     prev=stat[0]
     if(stable>4||i===10)write(n+'_initial.json',await summary(p))
     if(stable>4)break
   }
   const state=await summary(p);write(n+'_initial.json',state)
   log(n,Math.round((Date.now()-start)/1000),state.url,state.text.slice(0,1200),state.elements.filter(x=>/清池|井|荷池|清泉|水月|下载|[.]blend|池畔|池边/.test(x.join(' '))).slice(0,12))
 }catch(e){console.log('error',n,String(e));write(n+'_initial.json',await summary(p).catch(()=>({}))) }}
 await Promise.all([get(page,home,'library'),get(p2,kit.cameras.clearwell.url,'direct')])
 write('startup.json',{events,drops,errors})
 log(events.length,drops.length,errors.slice(0,3))
}).catch(e=>{console.error(e);process.exitCode=1}).finally(()=>clearInterval(timer))