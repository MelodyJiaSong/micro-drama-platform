const fs=require('fs'),ts=require(process.cwd()+'/node_modules/typescript')
function mod(name,deps){
 const exports={}
 const js=ts.transpileModule(fs.readFileSync('src/lib/'+name+'.ts','utf8'),{compilerOptions:{target:ts.ScriptTarget.ES2022,module:ts.ModuleKind.CommonJS}}).outputText
 new Function('exports','require',js)(exports,id=>deps[id])
 return exports
}
const api={fetchFile:async path=>({content:fs.readFileSync('../../../../'+path,'utf8')})}
const shot=mod("sceneShots",{'../api':api}),series=mod('seriesShots',{'../api':api,'./sceneShots':shot})
;(async()=>{
 const ep='ai_videos/xianjian_retake/episodes/ep01'
 const index=await shot.loadShotIndex(ep)
 const list=JSON.parse((await api.fetchFile(ep+'/_internal/scene_assets.json')).content)
 let count=0,variants=0,total=0
 for(const [key,s] of Object.entries(list.scenes)){
  const id=key.split('_')[1]
  const doc=s.part==='ep01'?await shot.loadSceneSheet(index,id):await series.loadSeriesScene(ep,id,s.part)
  const sheets=doc.variants??[doc]
  if(sheets[0].shots.length!==s.shots.length)throw Error(key)
  for(const sheet of sheets){
   if(doc.variants)series.selectEdition(doc,sheet.id)
   if(!sheet.shots.every((r,i)=>r.id==='st'+(i+1)))throw Error(key)
   variants++;total+=sheet.shots.length
  }
  count+=s.shots.length
 }
 console.log(Object.keys(list.scenes).length,count,variants,total)
})()
