from code import *
c=ui/'components'
(c/'AssetChecklist.tsx').write_text('''import { useState } from "react";
import "./AssetChecklist.css";

export type FileState = "ready" | "missing" | "invalid";
export type Row = {name:string; fileState?:FileState};
export const health = {ready:"已核对", missing:"缺失", invalid:"文件异常"};
export function AssetChecklist({rows, pending, href, accepted=false}:{
  rows:Row[]; pending:string[]; href?:string; accepted?:boolean
}){
  const [copied,copy]=useState("");
  const link=new URL(href||location.href,location.href).href;
  const count=rows.filter(r=>r.fileState==="ready").length;
  const ok=count===rows.length;
  return <section className="asset-check" aria-label="资产验收清单">
    <div><strong>原件 {count}/{rows.length} · {ok?"已齐备":"待补或修复"}</strong>
      <progress value={count} max={rows.length}/>
      <button onClick={async()=>{try{await navigator.clipboard.writeText(link);copy(link)}catch{window.prompt("复制主页链接",link)}}}>{copied===link?"已复制":"复制主页链接"}</button>
    </div>
    <ul>{rows.map(({name,fileState},i)=><li key={i} data-ok={fileState==="ready"}>
      {name}<b>{fileState==="ready"?"✓ ":"! "}{health[fileState||"missing"]}</b>
    </li>)}</ul>
    <div>{!ok?"文件校验未通过":pending.length?"待验收":accepted?"验收通过":"原件校验通过，未签核"}{pending.length>0 && " · "+pending.join("、")}</div>
  </section>
}
''','utf8')
(c/'AssetChecklist.css').write_text('''.asset-check{border:1px solid #8799ab55;border-radius:12px;padding:16px;margin:12px 0 18px;font-size:14px}
.asset-check>div{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.asset-check progress{accent-color:#259584;flex:1;min-width:80px;height:9px}
.asset-check ul{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,148px),1fr));gap:8px;margin:14px 0;padding:0;list-style:none}
.asset-check li{padding:10px;border-radius:7px;background:#cf75201a}
.asset-check li b{display:block;font-size:12px;color:#cf7724;margin-top:4px}
.asset-check li[data-ok=true]{background:#25958412}
.asset-check li[data-ok=true] b{color:#229483}
.asset-lib a{color:inherit;text-underline-offset:3px}
.asset-lib .asset-single{max-width:720px;margin:24px auto}
.asset-single figure button{width:100%}
.asset-single img,.asset-single video{width:100%;max-height:50vh;object-fit:contain}
.asset-single code{display:block;margin:10px 0;user-select:all}
''','utf8')
p=c/'ProductionCards.tsx'
edit(p,('type SpaceFile={','''import {AssetChecklist, type FileState} from "./AssetChecklist";
type SpaceFile={fileState:FileState;'''),('type StageProject={','type StageProject={layout:SpaceFile;missing:string[];status:string;'),('requested && env.projects?.[requested]?requested:env.instance','requested||env.instance'),('if(!project)return null;', 'if(!project)return <p role="alert">该环境没有此实例，请从资产库重新选择。</p>;'),('<a href={src(project.blender)} download={key+".blend"}>下载 Blender 工程</a>','''{project.blender.fileState==="ready" && <a href={src(project.blender)} download={key+".blend"}>下载 Blender 工程</a>}'''),('    <p>实例 {key}', '''    <AssetChecklist rows={[
      ...Object.entries(project.views).map(([n,f])=>({name:n==="广角空间总览"?"广角全景":n.startsWith("写实")?"环境母图":n,fileState:f.fileState})),
      {name:"Blender 模型",fileState:project.blender.fileState},{name:"空间布局文件",fileState:project.layout.fileState}
    ]} pending={project.missing} accepted={project.status==="current"}/>
    <p>材质 · {project.materials.join("、")}　固定物 · {project.anchors.join("、")}</p>
    <p>实例 {key}'''),('key={name} onClick={()=>{zoom','key={name} disabled={file.fileState!=="ready"} onClick={()=>{zoom'),('<img src={src(file)} alt={name}/>','{file.fileState==="ready" && <img src={src(file)} alt={name}/>}'),('Object.keys(project.views).map','Object.keys(project.views).filter(n=>project.views[n].fileState==="ready").map'),('{env && <EnvironmentStatus env={env}/>}','{env && !env.instance && <EnvironmentStatus env={env}/>}'))

