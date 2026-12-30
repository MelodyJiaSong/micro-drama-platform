// Rasterize technical layers in a browser. The clean plate remains its own input.
import fs from 'node:fs';
import {createRequire} from 'node:module';
const {chromium}=createRequire(process.cwd()+'/projects/ai_video_management/apps/ui/package.json')('playwright');
const jobs=JSON.parse(fs.readFileSync(process.argv[2],'utf8'));
const browser=await chromium.launch({channel:'chrome',headless:true,args:['--disable-gpu']});
try{
 const page=await browser.newPage();
 function url(path){
   if(!path)return '';
   const data=fs.readFileSync(path);
   return 'data:image/'+(data[0]===255?'jpeg':'png')+';base64,'+data.toString('base64');
 }
 for(const j of jobs){
   const buf=await page.evaluate(async({svg,under,insert})=>{
     const load=async src=>{const img=new Image();img.src=src;await img.decode();return img;};
     const img=await load('data:image/svg+xml;charset=UTF-8,'+encodeURIComponent(svg));
     const c=document.createElement('canvas');c.width=img.width;c.height=img.height;
     const ctx=c.getContext('2d');ctx.imageSmoothingQuality='high';
     if(under)ctx.drawImage(await load(under),0,0);
     ctx.drawImage(img,0,0);
     if(insert)ctx.drawImage(await load(insert),884,178,660,371);
     return c.toDataURL(under?'image/jpeg':'image/png',.97).split(',')[1];
   },{svg:j.svg,under:url(j.under),insert:url(j.insert)});
   fs.writeFileSync(j.out,Buffer.from(buf,'base64'));
 }
}finally{await browser.close()}
