import {useEffect,useMemo,useRef,useState} from "react";
import {Link} from "react-router-dom";
import {mediaUrl} from "../api";
import type {PublishedPerformance} from "../lib/characterDocuments";
import "./performance.css";

const fileLink=(path:string)=>"/file/"+encodeURIComponent(path);

function PairedPlayer({color,white,rate,moments}:{
  color:string;white:string;rate:number;moments?:Record<string,string>;
}) {
  const main=useRef<HTMLVideoElement>(null);
  const second=useRef<HTMLVideoElement>(null);
  const [speed,setSpeed]=useState(1);
  const [playing,setPlaying]=useState(false);
  const [frame,setFrame]=useState(0);
  const [lengths,setLengths]=useState([0,0]);
  const [fault,setFault]=useState("");
  const last=Math.max(0,Math.round(Math.min(...lengths)*rate)-1);
  const ready=last>0 && Math.abs(lengths[0]-lengths[1]) < 0.5/rate;
  const beats=Object.entries(moments??{}).filter(([u,label])=>/^\d+$/.test(u) && Number(u)<=last && typeof label==="string");
  const activeBeat=beats.filter(([u])=>Number(u)<=frame).at(-1)?.[0];

  function seek(n:number) {
    const next=Math.min(Math.max(0,n),last);
    main.current?.pause();
    second.current?.pause();
    setPlaying(false);
    if(main.current && second.current) main.current.currentTime=second.current.currentTime=next/rate;
    setFrame(next);
  }
  async function start() {
    const a=main.current,b=second.current;
    if (!a || !b || !ready) return;
    if (playing) {seek(Math.round(a.currentTime*rate));return;}
    if(frame>=last) {a.currentTime=b.currentTime=0;setFrame(0);}
    a.playbackRate=b.playbackRate=speed;
    setFault("");
    try {
      await Promise.all([a.play(),b.play()]);
      setPlaying(true);
    } catch {
      a.pause();b.pause();setPlaying(false);
      setFault("双版播放中断，可分别打开原件检查。");
    }
  }
  useEffect(()=>{
    const a=main.current,b=second.current;
    if(!a || !b) return;
    a.playbackRate=b.playbackRate=speed;
    if(!playing) return;
    let token=0;
    function sync(){
      if (!a || !b) return;
      if (a.ended || b.ended) {seek(last);return;}
      if (!b.seeking && Math.abs(b.currentTime-a.currentTime)>1.1/rate) b.currentTime=a.currentTime;
      setFrame(Math.min(last,Math.floor(a.currentTime*rate+0.001)));
      token=requestAnimationFrame(sync);
    }
    token=requestAnimationFrame(sync);
    return ()=>cancelAnimationFrame(token);
  },[playing,speed,rate,last]);
  const labels=["彩色版 · 导演审看","白模版 · Seedance 动作参考"];
  return <section className="motion-compare" aria-label="同帧对照">
    <div className="motion-duo">
      {[color,white].map((file,i)=><figure key={file}>
        <figcaption>{labels[i]}<Link to={fileLink(file)}>单看</Link></figcaption>
        <video ref={i ? second : main} muted playsInline preload="auto" aria-label={labels[i]}
          onError={()=>setFault(labels[i]+"加载失败，请检查原件。")}
          onLoadedMetadata={e=>{
            const duration=e.currentTarget.duration;
            setLengths(old=>old.map((v,j)=>i===j?duration:v));
          }} src={mediaUrl(file)}/>
      </figure>)}
    </div>
    <div className="motion-transport">
      <button type="button" className="motion-start" disabled={!ready} onClick={start}>{playing?"暂停":"同步播放"}</button>
      <button type="button" disabled={!ready || frame===0} onClick={()=>seek(frame-1)}>上一帧</button>
      <button type="button" disabled={!ready || frame>=last} onClick={()=>seek(frame+1)}>下一帧</button>
      <input type="range" aria-label="双版帧号" disabled={!ready} min={0} max={last} step={1}
        value={frame} onChange={e=>seek(Number(e.target.value))}/>
      <output>U{frame} / {last}　{(frame/rate).toFixed(2)} s</output>
      <select aria-label="对照速度" value={speed} onChange={e=>setSpeed(Number(e.target.value))}>
        {[1,.5,.25].map(s=><option key={s} value={s}>{s===1?"原速":s+" ×"}</option>)}
      </select>
    </div>
    {ready && beats.length>0 && <div role="group" aria-label="跳到关键动作" className="motion-beats">
      {beats.map(([u,label])=><button key={u} type="button" aria-pressed={u===activeBeat}
        onClick={()=>seek(Number(u))}><small>U{u}</small> {label}</button>)}
    </div>}
    {(fault || (last>0&&!ready)) && <p role="alert">{fault || "两条视频时长不同，暂不启用同帧播放。"}</p>}
  </section>;
}

const views:Record<string,string> = {
  Wide:"全景",Face:"正面",Side:"侧面",Back:"背面",ThreeQuarter:"前侧四分之三",Top:"俯视",
  Hero:"主视觉",High:"高机位",Hand:"手部",Contact:"接触点",FieldFront:"全场正面",FieldBack:"全场背面",
  FieldSide:"全场侧面",FieldTop:"全场俯视",FieldThree:"全场前侧",FieldThreeQuarter:"全场前侧四分之三",
};
const layers:Record<string,string>={Composite:"彩色",Body:"仅动作",White:"白模",Core:"核心轨迹"};
function photo(path:string,card:PublishedPerformance) {
  const tail=path.split("/").at(-1)!;
  const match=/^([a-zA-Z]+)(?:_([a-zA-Z]+))?_(\d+)\.png$/.exec(tail);
  if (!match) return null;
  const movie=path.startsWith("cinema/");
  const view=views[match[1]] || match[1];
  const time=Number(match[3]);
  const legacy=card.id==="k2003"&&path.startsWith("cinema/g01/");
  const layer=movie ? (card.signed.includes(path) ? "电影 · 入选" : card.signed.length||legacy ? "电影 · 历史" : "电影 · 候选")
    : (layers[match[2]] || match[2] || "其它");
  const version=path.split("/")[1];
  return {path,time,layer:movie && match[2]==="Body" ? layer+" · 关效" : layer,view,version};
}
type Photo=NonNullable<ReturnType<typeof photo>>;
function Gallery({items,dir,moments}:{items:Photo[];dir:string;moments?:Record<string,string>}){
  const [u,setU]=useState("");
  const [camera,setCamera]=useState("");
  const [pass,setPass]=useState("");
  const [rev,setRev]=useState("");
  const matches=items.filter(p=>(!u||String(p.time)===u)&&(!camera||camera===p.view)&&(!pass||pass===p.layer)&&(!rev||rev===p.version));
  function filter(title:string,field:keyof Photo,value:string,change:(s:string)=>void) {
    return <select aria-label={title} value={value} onChange={e=>change(e.target.value)}>
      <option value="">{title}</option>
      {[...new Set(items.map(p=>String(p[field])))].map(val=><option key={val} value={val}>
        {field==="time"?"U":""}{val}{field==="time" && typeof moments?.[val]==="string" ? " · "+moments[val] : ""}
      </option>)}
    </select>;
  }
  return <details className="motion-photos">
    <summary>多机位与电影图组 <small>{items.length} 张</small></summary>
    <div className="motion-filter">
      {filter("全部时刻","time",u,setU)}
      {filter("全部视角","view",camera,setCamera)}
      {filter("全部效果层","layer",pass,setPass)}
      {filter("全部版本","version",rev,setRev)}
      <button type="button" onClick={()=>{setU("");setCamera("");setPass("");setRev("");}}>重置</button>
      <span>显示 {matches.length} 张</span>
    </div>
    <div className="motion-grid">
      {matches.map(item=><Link key={item.path} to={fileLink(dir+item.path)}>
        <img loading="lazy" alt={item.layer+" · "+item.view+" U"+item.time} src={mediaUrl(dir+item.path)}/>
        <strong>U{item.time} · {item.view}</strong>
        <small>{item.layer} · {item.version}</small>
      </Link>)}
    </div>
    {!matches.length && <p>这个组合没有图片，可以切换版本或清除筛选。</p>}
  </details>;
}

export default function PerformancePanel({card,path,known}:{
  card:PublishedPerformance;path:string;known:string[];
}){
  const dir=path.slice(0,path.lastIndexOf("/")+1);
  const here=useMemo(()=>new Set(known.filter(p=>p.startsWith(dir)).map(p=>p.slice(dir.length))),[known,dir]);
  const images=useMemo(()=>[...here].filter(p=>p.startsWith("cinema/")||p.startsWith("Unity/"))
    .map(p=>photo(p,card)).filter((p):p is Photo=>!!p).sort((a,b)=>a.time-b.time||a.view.localeCompare(b.view,"zh-CN")),[here,card]);
  const root="Unity/"+card.version+"/";
  const movie=root+card.id+"_Wide_";
  const pkg=root+card.id+"_"+card.version+"_Unity.zip";
  const lead=here.has(card.lead)?card.lead:"";
  const raw=here.has(card.reference)?card.reference:"";
  const link=(name:string,label:string)=>here.has(name)?<Link to={fileLink(dir+name)}>{label}</Link>:null;
  return <article className="motion-review" aria-label={card.name+" · 表演资料"}>
    <header>
      <div><small>{card.character}　/　{card.id}　/　{card.version}　·　{card.rate} fps</small>
        <h1>{card.name}</h1></div>
      <div className="motion-state"><strong>替身预演 · {card.motion==="退回"?"动作修订中":
        card.technical!=="通过"?"工程待检":card.motion!=="通过"?"待动作复核":
        card.art==="通过"?"待本人确认":card.art==="退回"?"电影图修订中":"待图组复核"}</strong>
        <span>工程与导出 {card.technical}　动作 {card.motion}　电影图组 {card.art}</span></div>
    </header>
    <div className="motion-duo">
      <figure>
        <figcaption>{card.signed.includes(lead)?"已入选主视觉":"候选图 · 未批准"}
          {here.has("cinema/图组.md") && link("cinema/图组.md","逐图记录")}</figcaption>
        {lead?<Link to={fileLink(dir+lead)}><img src={mediaUrl(dir+lead)} alt={card.name+"主视觉"}/></Link>
          :<p className="motion-empty">本版暂无可用电影图</p>}
      </figure>
      <figure>
        <figcaption>原作实录 · 独立原速{link("ref/复玩索引.md","全部复玩")}</figcaption>
        {raw?<video aria-label="原作实录" src={mediaUrl(dir+raw)} controls playsInline preload="metadata"/>
          :<p className="motion-empty">本版未关联实录</p>}
      </figure>
    </div>
    {here.has(movie+"Composite.mp4") && here.has(movie+"White.mp4")
      ? <PairedPlayer color={dir+movie+"Composite.mp4"} white={dir+movie+"White.mp4"} rate={card.rate} moments={card.moments}/>
      : <p>成对的彩色或白模视频尚未就绪。</p>}
    <div className="motion-links">
      {link(pkg,"Unity 工程包")}{link(root+"说明.md","打开与重算")}{link(root+"逐帧对照.tsv","时钟对照")}
      {link("ref/原作观察.md","原作拆拍")}{link("独立复审.md","独立复审")}{link("版本记录.md","版本记录")}
      {link(root+"ground.tsv","逐帧离地")}{link("ref/复玩索引.md","复玩与输入")}
    </div>
    {!!images.length && <Gallery items={images} dir={dir} moments={card.moments}/>}
  </article>;
}
