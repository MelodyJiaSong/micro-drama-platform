from code import *
p=ui/'components/AssetLibrary.tsx'
s=p.read_text('utf8')
edit(p,('type Item = {','''import {AssetChecklist,health,type FileState} from "./AssetChecklist";
type Ref={id:string};
type Home={instance:string;views:Record<string,Ref>;master:Ref;layout:Ref;blender:Ref;deck:string;card:string;title:string;status:string;missing?:string[];variants?:Record<string,Home>};
type Item = { fileState:FileState;'''),(s[s.index('buildings?'):s.index('; drama:string;')], 'buildings?:Record<string,{state:string}>; environments?:Record<string,Home>'),('  if (a.kind==="image")','  if(a.fileState!=="ready")return <span>{health[a.fileState]}</span>;\n  if (a.kind==="image")'),('  const choices=', '''  const entries=homes.flatMap(h=>[h,...Object.values(h.variants||{})]);
  const links=(h:Home)=>[h.master,...Object.values(h.views),h.blender,h.layout];
  const count=(refs:Ref[])=>refs.filter(r=>byId.get(r.id)?.fileState==="ready").length;
  const homeUrl=(h:Home)=>"/drama?"+new URLSearchParams({drama:"ai_videos/"+data.drama,deck:h.deck,id:h.card,instance:h.instance});
  const go=(params:Record<string,string>)=>"/asset-library?"+new URLSearchParams({drama:data.drama,...params});
  const single=byId.get(q.get("asset")||"");
  const choices='''),('const packs=data.packages.filter','const packs=category==="角色"?data.packages.filter'),('p.characterId===subject);','p.characterId===subject):[];'),('link?items.filter(a=>a.id===link.id):[]','link&&byId.has(link.id)?[byId.get(link.id)!]:[]'),('  function tile','''  const packRows=pack?(["portrait","views","expressions","card","voice"] as const).map(slot=>({
    name:slot==="expressions"?"开心、悲伤、愤怒":labels[slot],fileState:byId.get(pack[slot]?.id||"")?.fileState
  })):[];
  const owner=entries.find(h=>links(h).some(r=>r.id===single?.id));
  function tile'''),('<button onClick={()=>{open(a)','<button disabled={a.fileState!=="ready"} onClick={()=>{open(a)'),('</small></figcaption>','''</small>{!single&&<a href={go({category:a.category,subject:a.subject,asset:a.id})}>原件主页 ↗</a>}</figcaption>'''),('    <span>{category===','    <span>{single?"原件主页":category==='),('homes.filter(h=>h.status==="current"&&!h.missing.length)','entries.filter(h=>h.status==="current"&&!h.missing?.length&&count(links(h))===8)'),('<>人物包 ·','category!=="角色"?category+" · "+choices.length+" 件":<>人物包 ·'),('p.status==="current"&&p.missing?.length===0','p.status==="current"&&p.missing?.length===0&&[p.card,p.portrait,p.views,p.expressions,p.voice].every(r=>r&&byId.get(r.id)?.fileState==="ready")'),('    {category==="背景" && homes.length>0','''    {q.has("asset") ? single ? <article className="asset-single">
      <a href={go({category:single.category,subject:single.subject})}>← {single.category} · {single.subject}</a>
      <h2>{single.title} · {labels[single.slot]||single.slot}</h2>
      {owner&&<a href={homeUrl(owner)}>所属环境 · {owner.title} ↗</a>}
      <AssetChecklist rows={[{name:single.version+" · "+states[single.status],fileState:single.fileState}]} pending={[]}/>
      {tile(single)}
      {single.fileState==="ready"&&single.path.endsWith(".blend")&&<a href={url(single)} download>下载 Blender 工程</a>}
      <code>{single.path}</code><code>SHA-256　{single.sha256}</code>
    </article>:<p role="alert">没有该资产编号</p> : <>
    {category==="背景" && homes.length>0'''),('处 · 点击审看','处 · {entries.length} 个状态 · 点击审看'),('''homes.map(h=><a key={h.card} href={"/drama?"+new URLSearchParams({drama:"ai_videos/"+drama,deck:h.deck,id:h.card})}>''','''entries.map(h=><a key={h.card+h.instance} href={homeUrl(h)}>'''),('return a && <span','return a?.fileState==="ready" && <span'),('''{h.title} · {h.status==="current"&&!h.missing.length?"完成":"待验收"}''','''{h.title} · {data.buildings?.[h.instance]?.state}<br/>原件 {count(links(h))}/8 · {count(links(h))!==8?"需修复":h.status==="current"&&!h.missing?.length?"完成":"待验收"}'''),('      <article>{!items.length','''      <article>{(q.has("subject")&&!search&&subject!==q.get("subject"))||(q.has("pack")&&!search&&pack?.id!==q.get("pack"))?"未找到对应资产或版本":!items.length'''),('        {environments.length>0 && <>','''        {entries.filter(h=>byId.get(h.master.id)?.subject===subject&&category==="背景").map(h=><p key={h.instance+h.card}><a href={homeUrl(h)}>{h.title} · {data.buildings?.[h.instance]?.state} · 资产主页 ↗</a></p>)}
        {!pack&&category!=="背景"&&<AssetChecklist rows={items.filter(a=>a.status==="current"||!items.some(i=>i.status==="current")).map(a=>({name:labels[a.slot]||a.version,fileState:a.fileState}))} pending={category==="角色"?["缺少角色包"]:[]}
          href={go({category,subject})}/>}
        {environments.length>0 && <>'''),(next(l for l in s.splitlines() if '人物包验收' in l),'''        {pack && <AssetChecklist rows={packRows} pending={pack.missing||[]} accepted={pack.status==="current"} href={go({category,subject,pack:pack.id})}/>}'''),('    <dialog ref','    </>}\n    <dialog ref'))

