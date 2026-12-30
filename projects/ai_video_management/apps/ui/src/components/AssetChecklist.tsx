import { useState } from "react";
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
