const fs=require('fs'), path=require('path'), crypto=require('crypto'), {chromium}=require('playwright')
const d=process.env.TRIAL_BASE, root=path.dirname(path.dirname(d)), instance=d.endsWith('cutwell01')?'shuiyue_cut':'shuiyue', kit=JSON.parse(fs.readFileSync(path.join(root,'kits','v2',instance+'_clearwell.json'),'utf-8'))
const file=n=>path.join(d,n), write=(n,o)=>fs.writeFileSync(file(n),JSON.stringify(o,null,2)+'\n'), log=console.log
const origin='http://127.0.0.1:8766', home=origin+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
const pause=ms=>new Promise(r=>setTimeout(r,ms))
const stamp=()=> new Date().toISOString()
async function visit(callback){
log('pw start',process.version,stamp());const browser=await chromium.launch({timeout:120000,headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',downloadsPath:d,args:['--disable-gpu-compositing','--disable-crash-reporter','--disable-background-networking','--disable-sync','--disable-component-update','--disable-extensions','--no-first-run','--disable-breakpad','--no-default-browser-check','--disable-client-side-phishing-detection','--disable-features=OptimizationHints,MediaRouter,AutofillServerCommunication','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--disable-gpu','--disable-dev-shm-usage','--renderer-process-limit=2','--disk-cache-size=20000000']})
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
visit(async({page,ctx,events,drops,errors})=>{
 const plans=[],history=[],failed=[],req=new Map()
 const trace=()=>write('ui_trace.json',{at:stamp(),instance,history,events,drops,failed,errors,loading:[...req.values()]})
 const addPage=p=>{
   p.setDefaultTimeout(60000);p.setDefaultNavigationTimeout(360000)
   p.on('request',r=>{if(r.url().startsWith(origin))req.set(r,{t:stamp(),url:r.url()})})
   p.on('requestfinished',r=>req.delete(r))
   p.on('requestfailed',r=>{failed.push({url:r.url(),e:r.failure()});req.delete(r)})
 }
 addPage(page);ctx.on('page',addPage)
 let current=page
 async function state(id,extra={}){
    const body=await current.evaluate(()=>{
      const root=document.querySelector('main')||document.body
      const trim=s=>(s||'').trim().replace(/\s+/g,' ').slice(0,115)
      return {url:location.href,title:document.title,text:root.innerText.split('词语有来处').at(-1).trim().slice(0,33000),controls:[...document.querySelectorAll('button,a,img,summary,select,[role=button],[role=treeitem],[role=tab]')].filter(n=>n.getClientRects().length>0&&(!n.closest('nav')||/清泉|方池|临设|水月宫|掠水|仙灵岛/.test(n.textContent))).map(n=>({tag:n.tagName,txt:trim(n.textContent)||n.alt||'',title:n.title,class:n.className,src:n.getAttribute('href')||n.getAttribute('src')||'',download:n.getAttribute('download'),parent:n.parentElement?.className,area:n.closest('article,section')?.className,bounds:[n.clientWidth,n.clientHeight],pixels:n.tagName==='IMG'?[n.naturalWidth,n.naturalHeight]:null})).filter(x=>!x.txt.startsWith('TC-'))}
    })
    write('ui_'+id+'.json',{at:stamp(),...body,...extra})
    log(id,stamp(),body.url.slice(-60),body.text.length,body.text.slice(-85),body.controls.filter(e=>e.tag==='IMG').length,req.size)
    trace()
 }
 async function go(u){
   const start=Date.now()
   const res=await current.goto(u,{waitUntil:'domcontentloaded',timeout:360000})
   history.push({goto:u,status:res?.status(),ms:Date.now()-start,time:stamp()});trace()
 }
 const url=instance==='shuiyue'?home:kit.cameras.clearwell.url
 await go(url)
 let step=1,last=0,previous='',done=false,lastActivity=Date.now()
 while(!done&&Date.now()-lastActivity<5400000){
   await pause(1500)
   const inFile=file('op'+step+'.json')
   if(!fs.existsSync(inFile)){
     if(Date.now()-last>30000){
       last=Date.now()
       const sig=await current.evaluate(()=>[document.body.innerText.length,document.images.length,document.body.innerText.slice(-45)].join('|'))
       if(sig!==previous){previous=sig;await state('now')}
       else trace()
     }
     continue
   }
   let sequence
   try{sequence=JSON.parse(fs.readFileSync(inFile,'utf8'))}catch(e){continue}
   for(const op of sequence){
     const t={start:stamp(),op};history.push(t)
     try{
       const element=op.css?current.locator(op.css):op.label?current.getByText(op.label,{exact:true}):null
       const loc=element&&(op.idx!==undefined?element.nth(op.idx):element)
       if(op.do==='end'){done=true;break}
       if(op.do==='home')await go(home)
       if(op.do==='direct')await go(kit.cameras[op.card||'clearwell'].url)
       if(op.do==='tab')current=ctx.pages()[op.page??(ctx.pages().length-1)]
       if(op.do==='esc')await current.keyboard.press('Escape')
       if(op.do==='wait')await loc.waitFor({state:'visible',timeout:op.ms||360000})
       if(op.do==='inspect')t.dom=await loc.evaluateAll(es=>es.map(x=>x.outerHTML.slice(0,1400)).slice(0,36))
       if(op.do==='click'||op.do==='scroll'||op.do==='download'||op.do==='image'){
          t.matched=await element.count()
          await loc.scrollIntoViewIfNeeded({timeout:40000})
          t.el=await loc.evaluate(n=>n.outerHTML.slice(0,740))
          if(op.do==='download'){
             const dl=current.waitForEvent('download',{timeout:240000});await loc.click();const dlr=await dl
             const stream=await dlr.createReadStream(),hash=crypto.createHash('sha256')
             let size=0
             for await(const bytes of stream){hash.update(bytes);size+=bytes.length}
             const sha=hash.digest('hex')
             t.download={url:dlr.url(),name:dlr.suggestedFilename(),size,sha,match:sha===kit.project.sha256,error:await dlr.failure()}
             await dlr.delete()
          }else if(op.do==='click')await loc.click({timeout:50000})
          else if(op.do==='image'){
            t.image=await loc.evaluate(async n=>{
               await n.decode()
               return {url:n.currentSrc,pixels:[n.naturalWidth,n.naturalHeight],screen:[n.clientWidth,n.clientHeight],container:n.parentElement.outerHTML.slice(0,540)}
            })
            if(t.image.url.startsWith(origin)){
               const r=await ctx.request.get(t.image.url,{timeout:240000,maxRedirects:0})
               const hash=crypto.createHash('sha256').update(await r.body()).digest('hex')
               t.image.digest=hash;t.image.status=r.status()
               t.image.kitMatches=JSON.parse(fs.readFileSync(file('inventory.json'))).items.filter(row=>row.actual===hash).map(r=>r.role)
               await r.dispose()
            }
          }
       }
       await pause(op.delay??800);t.end=stamp()
       if(op.id)await state(op.id,{result:t})
     }catch(e){t.error=String(e).slice(0,1200);log('error',op.id,t.error);await state('error'+step,{result:t}).catch(()=>{});if(!op.continue)break}
     trace()
   }
   write('op'+step+'_done.json',{at:stamp(),step,tabs:ctx.pages().map(p=>p.url())})
   lastActivity=Date.now();step++;last=0;trace()
 }
 log('end',history.length,events.length)
}).catch(e=>{console.error(e);process.exitCode=1})