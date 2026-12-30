const fs = require('node:fs'), path = require('node:path'), crypto = require('node:crypto')
const {chromium} = require(path.resolve('.venv/Lib/site-packages/playwright/driver/package'))
const read=p=>JSON.parse(fs.readFileSync(p,'utf8'))
const kit = read(path.join(__dirname,'../../kits/v2/shuiyue_pill.json'))
const nodes = read('ai_videos/xianjian_retake/_internal/environment_spaces.json').nodes
const chain=[]
for(let s=kit.space;s;s=nodes[s].parent) chain.unshift(s)
const origin='http://127.0.0.1:8766'
const start=origin+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
const output=path.join(__dirname,process.argv[2]||'web1')
fs.mkdirSync(output)
const stamp=()=>new Date().toISOString()
const log=(event,info={})=>{fs.appendFileSync(path.join(output,'events.jsonl'),JSON.stringify({at:stamp(),event,...info})+'\n');console.log(stamp(),event,JSON.stringify(info).slice(0,185))}
const webTimeout=660000
const short=50000
const shaFile=async(f)=>{let hash=crypto.createHash('sha256');for await (const part of fs.createReadStream(f))hash.update(part);return hash.digest('hex')}
const urlOf=(p)=>new URL(p,origin)
const selected=(p,params)=>Object.entries(params).every(([k,v])=>urlOf(p).searchParams.get(k)===v)
const viewRefs=Object.values(kit.cameras).flatMap(c=>Object.values(c.views))
const byPath=Object.fromEntries(viewRefs.map(v=>[v.path,v.sha256]))
;(async()=>{
 let browser,page
 try {
  browser=await chromium.launch({headless:true,executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',timeout:180000,downloadsPath:output,args:['--disable-background-networking','--disable-sync','--disable-extensions','--disable-component-update','--no-first-run','--no-default-browser-check','--disable-gpu','--disable-breakpad','--disable-default-apps','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--renderer-process-limit=2']})
  log('start',{browser:browser.version(),start,chain,scope:'local GET/HEAD only, shuiyue'})
  const ctx=await browser.newContext({acceptDownloads:true,serviceWorkers:'block',viewport:{width:1500,height:1000},locale:'zh-CN',deviceScaleFactor:1})
  await ctx.route('**/*',async r=>{
   const q=r.request(),u=urlOf(q.url())
   if (u.origin!==origin || !['GET','HEAD'].includes(q.method()) || q.resourceType()==='media' || /(?:\.(?:mp4|mov|webm|mp3|wav)|\/shots?\/)/i.test(decodeURIComponent(u.pathname+u.search))) {
    if(q.resourceType()!=='media')log('skip',{type:q.resourceType(),path:u.origin===origin?u.pathname:'external',method:q.method()})
    return r.abort()
   }
   return r.continue()
  })
  page=await ctx.newPage()
  page.setDefaultTimeout(short)
  page.setDefaultNavigationTimeout(webTimeout)
  page.on('pageerror',e=>log('pageerror',{message:e.message.slice(0,230)}))
  page.on('response',async response=>{
   let u=urlOf(response.url()), p=u.searchParams.get('path')
   if (p in byPath && response.status()===200) {
    try {
     let hash=crypto.createHash('sha256').update(await response.body()).digest('hex')
     log('image-response',{path:p,hash,matched:byPath[p]===hash})
    } catch(e){log('image-body-error',{message:e.message.slice(0,120),path:p})}
   } else if (response.status()>=400 || ['xhr','fetch','document'].includes(response.request().resourceType()))log('response',{path:u.pathname,code:response.status()})
  })
  const snap=async label=>{
   const content=await page.evaluate(()=>{
    const article=document.querySelector('article.place-library')
    const review=document.querySelector('.engine-review')
    const node=article||review||document.querySelector('main')||document.body
    const links=Array.from(document.querySelectorAll('a[href]')).filter(a=>/丹房|双层瓷|瓶列|正殿|水月宫|首访|实例工程|室内|内殿|仙灵岛/.test(a.innerText)&&a.innerText.length<150).map(a=>({t:a.innerText,href:a.getAttribute('href'),area:a.closest('article,nav,aside')?.className||'other',visible:a.getClientRects().length>0}))
    return {title:document.title,url:location.href,h1:document.querySelector('.place-library h1')?.innerText,crumbs:document.querySelector('.place-library nav')?.innerText,links,
     status:document.querySelector('[aria-label="环境包必验"]')?.innerText,checks:node.innerText.slice(0,1600),
     downloads:[...document.querySelectorAll('a[download],a[href*="environment-file"]')].map(a=>({text:a.innerText,href:a.href})),
     imgs:[...node.querySelectorAll('.er-tile img,.place-grid img')].filter(i=>i.alt || /pill/.test(i.src)).map(i=>({alt:i.alt,src:i.src,w:i.naturalWidth,h:i.naturalHeight})),zoomCount:node.querySelectorAll('.er-tile').length,
     stateInfo:document.querySelector('.space-spec')?.innerText,
     aside:Array.from(document.querySelectorAll('nav,aside')).filter(n=>/丹房|仙灵岛|水月宫/.test(n.innerText)).map(n=>[n.className,n.innerText.split('\n').filter(t=>/丹房|水月宫|仙灵岛|药瓶|首访/.test(t)).slice(0,12)])}
   })
   fs.writeFileSync(path.join(output,label+'.json'),JSON.stringify(content,null,1))
   log('page',{label,name:content.h1,url:content.url,downloads:content.downloads.length,tiles:content.zoomCount})
   await page.screenshot({path:path.join(output,label+'.png'),timeout:90000,animations:'disabled'}).catch(e=>log('screenshot-error',{label,message:e.message.slice(0,150)}))
   return content
  }
  const open=async url=>{await page.goto(url,{waitUntil:'domcontentloaded',timeout:webTimeout})}
  const readyRoom=async id=>{
   await page.locator('.place-library h1').filter({hasText:nodes[id].title}).first().waitFor({state:'visible',timeout:webTimeout})
  }
  const clickLink=async (scope,params,tag='link')=>{
   let links=page.locator(scope+' a[href]')
   await links.first().waitFor({state:'visible',timeout:webTimeout})
   let hrefs=await links.evaluateAll(ns=>ns.map(n=>n.href))
   const num=hrefs.findIndex(s=>selected(s,params))
   if(num<0)throw Error('link not found '+tag+' '+JSON.stringify(params)+' '+hrefs.slice(0,4))
   log('click',{tag,href:hrefs[num]})
   await links.nth(num).click({timeout:short})
   await page.waitForURL(url=>selected(url.href,params),{timeout:short,waitUntil:'domcontentloaded'})
  }
  let roomURL
  try{
   await open(start)
   await readyRoom(chain[0]);await snap('root')
   for(let i=1;i<chain.length;i++){
    const id=chain[i]
    await clickLink('.place-library .place-grid',{space:id},id)
    await readyRoom(id)
    await snap('level'+i)
   }
   await clickLink('.place-library .place-chips',{space:kit.space,instance:kit.instance},'state')
   await readyRoom(kit.space);roomURL=page.url()
   await snap('room')
   await clickLink('.place-library .place-chips',{space:'shuiyue.palace'},'adjacent')
   await readyRoom('shuiyue.palace');await snap('adjacent')
   await clickLink('.place-library .place-chips',{space:kit.space},'return')
   await readyRoom(kit.space);await snap('fromHall')
  }catch(e){log('tree-error',{message:String(e).slice(0,600)});await snap('treeFault')}
  const room=async()=>{
   if(!selected(page.url(),{space:kit.space,instance:kit.instance})){
    if(!roomURL)roomURL=start+'&space=shuiyue.pill&instance=shuiyue'
    await open(roomURL)
   }
   await readyRoom(kit.space)
  }
  for(const [id,entry] of Object.entries(kit.cameras)){
   try{
    try {
     await room()
     await clickLink('.place-library .place-grid',{id,instance:kit.instance,deck:'moon'},'camera-'+id)
    }catch(e){log('cardlink-error',{id,message:String(e).slice(0,380)});await open(entry.url)}
    await page.locator('.engine-review .er-tile').first().waitFor({state:'visible',timeout:webTimeout})
    const tiles=page.locator('.engine-review .er-tile')
    await tiles.first().scrollIntoViewIfNeeded()
    const n=await tiles.count()
    await snap(id)
    for(let j=0;j<n;j++){
     const tile=tiles.nth(j),label=await tile.innerText()
     if(!await tile.isEnabled()){log('disabled',{id,j,label});continue}
     try{
      await tile.click()
      const dialog=page.locator('dialog.er-zoom[open]')
      const img=dialog.locator('img')
      await img.waitFor({state:'visible',timeout:120000})
      await img.evaluate(el=>el.decode(),null,{timeout:120000})
      const info=await img.evaluate(i=>({alt:i.alt,src:i.src,width:i.naturalWidth,height:i.naturalHeight,shown:[i.clientWidth,i.clientHeight],otherButtons:Array.from(i.closest('dialog').querySelectorAll('button')).map(b=>b.innerText).slice(0,12)}))
      const ref=entry.views[info.alt]
      log('zoom',{id,j,label,...info,matched:!!ref&&selected(info.src,{path:ref.path,v:ref.sha256})})
      if([0,4].includes(j))await page.screenshot({path:path.join(output,id+'Zoom'+j+'.png'),timeout:90000})
      await dialog.getByRole('button',{name:'关闭',exact:true}).click()
      await dialog.waitFor({state:'hidden'})
     }catch(e){log('zoom-error',{id,j,message:String(e).slice(0,240)});await page.keyboard.press('Escape')}
    }
    const anch=page.locator('.engine-review summary').filter({hasText:'固定物与推定坐标'})
    if(await anch.count()){await anch.first().click();log('anchor-table',{id,text:await page.locator('.engine-review details[open]').last().innerText()})}
    const inst=page.locator('a.er-instance')
    if(await inst.count()){
     log('instance-link',{id,href:await inst.first().getAttribute('href')})
     await inst.first().click()
     await page.locator('.place-instance').waitFor({timeout:webTimeout})
     await snap('instanceFrom'+id)
    }
   }catch(e){log('camera-error',{id,message:String(e).slice(0,420)});await snap(id+'Fault')}
  }
  try{
   await room()
   await clickLink('.place-library .place-chips',{space:'shuiyue',instance:'shuiyue'},'project')
   await page.locator('.place-instance').waitFor({timeout:webTimeout})
   await page.locator('.place-instance summary').filter({hasText:'工程路径'}).click()
   await snap('instance')
   for(const what of ['project','layout']){
    const tag=what==='project'?'下载实例 Blender 工程':'布局文件'
    try{
     const a=page.locator('.place-instance a[download]').filter({hasText:tag})
     const url=await a.first().getAttribute('href')
     const [download]=await Promise.all([page.waitForEvent('download',{timeout:webTimeout}),a.first().click({timeout:60000})])
     const f=await download.path(),sha256=await shaFile(f)
     log('download',{what,name:download.suggestedFilename(),url,bytes:fs.statSync(f).size,sha256,matched:sha256===kit[what].sha256&&selected(url,{path:kit[what].path,instance:kit.instance,v:sha256})})
    }catch(e){log('download-error',{what,message:String(e).slice(0,350)})}
   }
  }catch(e){log('project-error',{message:String(e).slice(0,380)});await snap('projectFault')}
  log('done')
 }catch(e){log('fatal',{message:String(e).slice(0,720)});process.exitCode=1}
 finally{if(browser)await browser.close()}
})()
