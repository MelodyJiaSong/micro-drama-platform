import { useEffect, useMemo, useRef, useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Link, useLocation } from "react-router-dom";
import { readPublication, downloadPublication, type Publication, PUBLIC_ASSETS_PATH, publicFileUrl, chapterAnchor, headingAnchor, proofHref, proofId, validRender, type PublicCatalog } from "../lib/publicAssets";
import { ZoomableImage } from "./ZoomableImage";

type Attachment = { project?:string; file:string; sha256:string; svg?:string; preview?:{file:string;sha256:string} };
type Guide = NonNullable<PublicCatalog["handbook"]>;

export { chapterAnchor };

/** Only resolve files explicitly owned by a current published instance. */
export function bookMedia(data:PublicCatalog) {
  const map = new Map<string,Attachment>();
  for (const item of data.items) {
    const prefix="background/"+item.id+"/";
    const model=item.spaces;
    const project=model?PUBLIC_ASSETS_PATH+"?id="+item.id+"&instance="+model.instance:undefined;
    if (item.blender) {
      const base=item.blender, viewer=base.preview;
      map.set(prefix+base.file,project?{...base,project}:base);
      // The ZIP always uses the stable filename, even when a browser is serving a hashed revision.
      map.set(prefix+item.id+".glb",project?{...viewer,project}:viewer);
    }
    if(model && item.assembly) {
      const path=prefix+"instances/"+model.instance+"/";
      map.set(path+item.assembly.file,{...item.assembly,project});
      for(const f of item.stateImages??[])map.set(path+"states/"+f.file,f);
    }
    if (item.plan) map.set(prefix+item.plan.file,item.plan.preview??item.plan);
    for (const r of item.renders??[]) {
      if (validRender(item,r)) map.set(prefix+"renders/"+r.file,r);
    }
    for (const v of item.views) map.set(prefix+"views/"+v.file,v);
  }
  return map;
}

const media=(f:Attachment)=>f.svg?"data:image/svg+xml;base64,"+f.svg:publicFileUrl(f.file,f.sha256);

export function DocumentButton({doc,label}:{doc:Publication;label:string}) {
  const [failed,setFailed]=useState(false);
  const save=()=>{
    setFailed(false);
    void downloadPublication(doc).catch(()=>setFailed(true));
  };
  return <><button type="button" onClick={save}>{label} ↓</button>
    {failed && <span role="alert">文件校验或读取失败，请刷新后重试。</span>}</>;
}

export async function downloadHandbook(data:PublicCatalog) {
  if(!data.handbook)throw new Error("图册仍在制作中。");
  const content=await readPublication(data.handbook);
  saveHandbook(content,bookMedia(data));
}

function saveHandbook(content:string, files:Map<string,Attachment>) {
  // Standalone Markdown uses localhost links. The ZIP and the project itself use relative paths.
  const online=content.replace(/\]\((background\/[^)]+)\)/g,(plain:string,name:string)=>{
    const f=files.get(name);
    return f?"]("+new URL(f.project??media(f),window.location.origin).href+")":plain;
  }).replaceAll("http://127.0.0.1:5174/",window.location.origin+"/");
  const a=document.createElement("a");
  a.href=URL.createObjectURL(new Blob([online],{type:"text/markdown;charset=utf-8"}));
  a.download="公共资产库.md";
  a.click();
  window.setTimeout(()=>URL.revokeObjectURL(a.href),1000);
}

function jumpTo(heading:string) {
  try {document.getElementById(decodeURIComponent(heading))?.scrollIntoView({block:"start"});}
  catch { /* Leave a malformed external fragment at the index. */ }
}

export default function PublicAssetBook({data,guide}:{data:PublicCatalog;guide:Guide}) {
  const [content,setContent]=useState("");
  const [error,setError]=useState("");
  const [reload,setReload]=useState(0);
  const files=useMemo(()=>bookMedia(data),[data]);
  const comparisons=useMemo(()=>{
    const targets=new Map<string,string>();
    for (const a of data.items) for (const r of a.renders??[]) if(validRender(a,r))
      targets.set(r.file,proofHref(a.id,proofId(r)));
    return targets;
  },[data]);
  const covers=useMemo(()=>{
    const byChapter=new Map<string,Attachment>();
    for(const item of data.items) {
      const photo=item.views.find(v=>v.key==="front");
      if(!photo)continue;
      const ref="#"+chapterAnchor(item.id,item.name);
      byChapter.set(ref,photo.thumbnail??photo);
      byChapter.set(encodeURI(ref),photo.thumbnail??photo);
    }
    return byChapter;
  },[data]);
  const {hash}=useLocation();
  const article=useRef<HTMLElement>(null);
  useEffect(()=>{
    let live=true;
    setError("");
    setContent("");
    readPublication(guide).then(text=>{if(live)setContent(text);},
      (err:unknown)=>{if(live)setError(err instanceof Error?err.message:"暂时无法读取图册");});
    return ()=>{live=false;};
  },[guide,reload]);
  useEffect(()=>{
    if(!content)return;
    if(hash)jumpTo(hash.slice(1));
    else article.current?.scrollIntoView({block:"start"});
  },[hash,content]);
  const save=()=>saveHandbook(content,files);
  return <article ref={article} className="pa-book">
    <nav className="pa-row pa-book-bar" aria-label="图册工具">
      <Link to={PUBLIC_ASSETS_PATH}>← 公共资产库</Link>
      <div className="pa-row">
        <Link to="?book=1#场地索引" onClick={()=>jumpTo("场地索引")}>场地索引</Link>
        <button type="button" disabled={!content} onClick={save}>下载 MD（本机链接）</button>
        {guide.bundle.manifest&&<DocumentButton doc={guide.bundle.manifest} label="全库校验表"/>}
        <a className="pa-bundle" href={media(guide.bundle)} download={guide.bundle.file}>
          离线图册和全部工程 ↓　{(guide.bundle.bytes/1048576).toFixed(1)} MB
        </a>
      </div>
    </nav>
    {error?<p role="alert">{error} <button type="button" onClick={()=>setReload(i=>i+1)}>重新读取</button></p>
    : !content?<p role="status">正在打开公共资产库.md…</p>
    : <div className="pa-book-body">
      <ReactMarkdown remarkPlugins={[remarkGfm]} components={{
        h2:({children})=><h2 id={headingAnchor(String(children))}>{children}</h2>,
        table:({children})=><div className="pa-book-table"><table>{children}</table></div>,
        img:({src,alt})=>{
          const f=files.get(src??"");
          if(!f)return <span role="alert">未登记图片 {alt}</span>;
          return <ZoomableImage loading="lazy" alt={alt??f.file} src={media(f)}
            className={src?.endsWith(".svg")?"pa-book-plan":"pa-book-photo"}/>;
        },
        a:({href="",children})=>{
          if(href.startsWith("#")) {
            const cover=covers.get(href);
            return <Link to={{search:"?book=1",hash:href}} className={cover?"pa-location":undefined}
              onClick={()=>jumpTo(href.slice(1))}>
              {cover&&<img className="pa-location-cover" alt="" src={media(cover)} width="88" height="50" decoding="async"/>}
              {children}
            </Link>;
          }
          const f=files.get(href);
          if(f?.project)return <Link to={f.project}>{children} ↗</Link>;
          if(f&&comparisons.has(f.file))return <Link to={comparisons.get(f.file)!}>{children} ↗</Link>;
          if(f)return <a download={f.file} href={media(f)}>{children}</a>;
          if(href.startsWith("http://127.0.0.1:5174/"))return <Link to={href.slice("http://127.0.0.1:5174".length)}>{children}</Link>;
          if(href.startsWith("https://"))return <a target="_blank" rel="noopener noreferrer" href={href}>{children} ↗</a>;
          return <span role="alert">未登记链接 {children}</span>;
        },
      }}>{content.replace("<!-- catalogue:auto -->","")}</ReactMarkdown>
    </div>}
  </article>;
}
