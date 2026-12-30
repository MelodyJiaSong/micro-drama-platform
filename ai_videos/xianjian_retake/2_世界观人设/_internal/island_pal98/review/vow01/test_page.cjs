const fs = require('node:fs'), crypto = require('node:crypto'), path = require('node:path'), readline = require('node:readline')
const here=__dirname
const join=(n)=>path.join(here,n)
const temp=join('ui_tmp_'+process.pid)
fs.mkdirSync(temp,{recursive:false})
for(const k of ['TMP','TEMP','TMPDIR'])process.env[k]=temp
const {chromium}=require(path.resolve('.venv/Lib/site-packages/playwright/driver/package/index.js'))
const inst=path.basename(here)==='vow01'?'shuiyue':'shuiyue_wedding'
const home='http://127.0.0.1:8766', start=home+'/drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background'
const listed=home+'/drama?drama=ai_videos%2Fxianjian_retake&deck=moon&id=vow&instance='+inst
const log=(info)=>fs.appendFileSync(join('ui_events.jsonl'),JSON.stringify({at:new Date(),...info})+'\n')
const print=(info)=>console.log('UI:'+JSON.stringify(info))
let page, browser, ctx, title,queue=[]
const valid=url=>url.startsWith(home+'/')
const snap=async n=>{if(!/^[A-Za-z0-9_-]+$/.test(n))throw Error('name');const p=join(n+'.png');if(fs.existsSync(p))throw Error('existing'); const b=await page.screenshot({path:p,timeout:40000});return [n+'.png',crypto.createHash('sha256').update(b).digest('hex')]}
const dom=async (expr,extra)=>page.evaluate(expr,extra)
const waitFor=async (selector,ms=200000)=>page.locator(selector).first().waitFor({state:'visible',timeout:ms})
const goto=async u=>{if(!valid(u))throw Error('scope');return (await page.goto(u,{waitUntil:'domcontentloaded',timeout:270000}))?.status()}
const brief=async()=>dom(()=>({title:document.title, size:document.body.innerText.length, headings:[...document.querySelectorAll('h1,h2,h3')].map(x=>x.innerText).filter(Boolean).slice(0,20)}))
const readImage=async l=>{await l.evaluate(x=>x.decode());return l.evaluate(x=>({src:x.currentSrc||x.src,w:x.naturalWidth,h:x.naturalHeight,shown:[x.clientWidth,x.clientHeight],alt:x.alt}))}
const download=async l=>{let u=await l.evaluate(a=>a.href);if(!valid(u))throw Error('nonlocal');let dl=page.waitForEvent('download',{timeout:240000});await l.click({timeout:40000});let d=await dl;const hash=crypto.createHash('sha256');let size=0;for await (let b of await d.createReadStream()){hash.update(b);size+=b.length}let r={href:u,url:d.url(),name:d.suggestedFilename(),size,sha256:hash.digest('hex'),error:await d.failure()};await d.delete();return r}
async function init(){
browser=await chromium.launch({executablePath:'C:/Program Files/Google/Chrome/Application/chrome.exe',headless:true,downloadsPath:temp,timeout:155000,args:['--disable-background-networking','--disable-sync','--disable-component-update','--disable-domain-reliability','--disable-extensions','--no-first-run','--disable-crash-reporter','--disable-breakpad','--no-proxy-server','--host-resolver-rules=MAP * ~NOTFOUND, EXCLUDE 127.0.0.1','--disable-gpu','--disk-cache-size=1']})
ctx=await browser.newContext({viewport:{width:1580,height:1040},locale:'zh-CN',acceptDownloads:true,serviceWorkers:'block'})
await ctx.route('**/*',rt=>{let req=rt.request(), u=req.url(); if(!valid(u)||!['GET','HEAD'].includes(req.method())){log({blocked:req.method(),local:valid(u)?u:'nonlocal'});return rt.abort()}return rt.continue()})
page=await ctx.newPage()
page.on('pageerror',e=>log({pageError:String(e).slice(0,400)}))
page.on('response',r=>{if(valid(r.url())&&(r.status()>=400||/drama\?|vow|shuiyue|environment/.test(r.url())))log({url:r.url(),response:r.status()})})
page.setDefaultTimeout(35000)
log({version:browser.version(),inst,start,listed,viewport:page.viewportSize(),rule:'127.0.0.1:8766 GET/HEAD only'})
const input=readline.createInterface({input:process.stdin})
for await(let line of input){const {id,work,label}=JSON.parse(line)
try{if(work==='end'){await browser.close();log({id,closed:true});print({id,closed:true});return}
const result=await eval('(async()=>{'+work+'})()')
const row={id,label,url:page.url(),result};log(row);print(row)}
catch(e){const row={id,label,url:page.url(),error:String(e.stack).slice(0,1450)};log(row);print(row)}
}}
init().catch(e=>{print({error:String(e.stack)});process.exitCode=1})
