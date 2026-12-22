import { useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import { StoryboardFeedback } from "./src/components/StoryboardFeedback";
import { StoryboardPlayer } from "./src/components/StoryboardPlayer";
import { clock, filmIndexAt } from "./src/lib/episodePreview";

const read = id => JSON.parse(document.getElementById(id).textContent);
const doc = read("notes");
window.embedded = {};
for (const [path, bytes] of Object.entries(read("files"))) {
  const raw = atob(bytes);
  const array = new Uint8Array(raw.length);
  for (let i = 0; i < raw.length; i++) array[i] = raw.charCodeAt(i);
  window.embedded[path] = URL.createObjectURL(new Blob([array], { type: path.endsWith(".m4a") ? "audio/mp4" : "image/webp" }));
}
document.getElementById("files").remove();
function Review() {
  const media = useRef(null);
  const [t, at] = useState(0);
  const current = filmIndexAt(t, doc.items);
  const item = doc.items[current];
  const jump = sec => {
    if (!media.current) return;
    media.current.currentTime = sec + .03;
    at(sec + .03);
    void media.current.play().catch(()=>{});
  };

  return <>
    <header><span>{doc.eyebrow}</span><h1>{doc.title}</h1>
      <p>{clock(doc.duration)}　/　{doc.items.length} 镜　/　{doc.count} 张静帧　/　X28 和 S33 · 内部试片</p></header>
    <div className="screen">
      <StoryboardPlayer master={media} notes={doc} revision={0} positionTarget={()=>{}} update={at} seek={jump} />
      {doc.chapters.map(ch=><div className="chapter" key={ch.id}><button className="chapter-jump" aria-current={ch.id===item.chapter?"step":undefined} onClick={()=>jump(ch.t)}>{ch.title}　<span>{clock(ch.t)}</span></button>
      <nav aria-label={ch.title+"逐镜定位"}>{doc.items.filter(row=>row.chapter===ch.id).map((row,i)=>
        <button key={row.title} title={ch.title+" / "+row.title} aria-label={ch.title+" / "+row.title} aria-pressed={row===item} onClick={()=>jump(row.t)}>{i+1}</button>)}</nav></div>)}
    </div>
    <article><div className="line"><b>{doc.chapters.find(ch=>ch.id===item.chapter)?.title}　{item.title}</b><code>{clock(item.t)} – {clock(item.end)}</code>
      <StoryboardFeedback master={media} now={t} setNow={at} notes={doc} /></div>
      <small>点画面播放或暂停，用左右键切镜。可切换器乐版、实机配乐与纯对白。此文件离线使用，不联网、不发送意见。</small>
    </article>
  </>;
}
createRoot(document.getElementById("root")).render(<Review />);
