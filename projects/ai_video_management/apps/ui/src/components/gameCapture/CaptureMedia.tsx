import { useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { mediaUrl } from "../../api";
import { clockTime, sourceUrl, trialLinks, type Capture, type CaptureItem } from "../../lib/gameCapture";
import { reviewHref } from "../../lib/reviewNavigation";
import { ZoomableImage } from "../ZoomableImage";
import { Icon } from "./Icon";

const sameBatch = (a: CaptureItem, b: CaptureItem): boolean => a.id.split("/")[0] === b.id.split("/")[0];
const inRange = (clip: CaptureItem, time: number): boolean =>
  time >= clip.at_ms && (clip.end_ms == null || time < clip.end_ms);

function closeUp(item: CaptureItem, natural: number): React.CSSProperties {
  const [x, y, width] = item.focus!;
  return { width: 100 * natural / width + "%", left: -100 * x / width + "%", top: -100 * y / item.focus![3] + "%" };
}

/** Only the viewport changes. The referenced image is always the full original. */
export function Frame({ item, media, fail }: {
  item: CaptureItem; media: string; fail?: () => void;
}): JSX.Element {
  const [natural, setNatural] = useState(0);
  if (!item.focus) return <img src={media} alt="" loading="lazy" onError={fail} />;
  const [, , w, h] = item.focus;
  return <span className="gc-focus"><span style={{ aspectRatio: w + "/" + h, width: "min(100cqw, " + 100 * w / h + "cqh)" }}>
    <img alt={fail ? item.title : ""} src={media} style={closeUp(item, natural)} onError={fail}
      onLoad={e => setNatural(e.currentTarget.naturalWidth)} />
  </span></span>;
}

export function replayLink(params: URLSearchParams, data: Capture, item: CaptureItem): string | null {
  if (["record", "ambient"].includes(item.category) || item.superseded) return null;
  const recording = data.items.find(i => ["record", "ambient"].includes(i.category) && i.kind === "video" && !i.issue &&
    !i.superseded && sameBatch(i, item) && inRange(i, item.at_ms));
  if (!recording) return null;
  const next = new URLSearchParams({ drama: params.get("drama") || "", scene: data.scene.id, view: "items",
    category: recording.category, item: recording.id, at: String(item.at_ms) });
  if (params.get("deck") === "game") next.set("deck", "game");
  return "?" + next;
}

export function CaptureMedia({ data, item }: { data: Capture; item: CaptureItem }): JSX.Element {
  const [params] = useSearchParams();
  const [failed, setFailed] = useState(false);
  const [full, setFull] = useState(false);
  const video = useRef<HTMLVideoElement>(null);
  const at = Number(params.get("at"));
  const media = sourceUrl(data, item);
  const fail = (): void => setFailed(true);
  const poster = item.kind === "video" ? data.items.find(i => i.kind === "image" && !i.superseded &&
    !i.issue && sameBatch(i, item) && inRange(item, i.at_ms) && !i.focus) : null;
  useEffect(() => {
    const node = video.current;
    if (!node || !inRange(item, at)) return;
    const seek = (): void => { node.currentTime = (at - item.at_ms) / 1000; };
    if (node.readyState >= 1) seek();
    else node.addEventListener("loadedmetadata", seek, { once: true });
    return () => node.removeEventListener("loadedmetadata", seek);
  }, [at, item.at_ms, item.end_ms]);
  if (failed || item.issue) return <div role="alert" className="gc-screen gc-missing">
    {item.issue || "无法预览此文件，请检查格式或录制是否完整。"}
  </div>;
  if (item.kind === "video") {
    const anchors = item.category === "record" ? data.items.filter(i =>
      (i.category === "motion" || i.category === "pickup") && !i.superseded && !i.issue &&
      sameBatch(i, item) && inRange(item, i.at_ms)).sort((a, b) => a.at_ms - b.at_ms) : [];
    return <>
      <div className="gc-screen">
        <video controls preload="metadata" playsInline src={media} aria-label={item.title} ref={video}
          poster={poster ? sourceUrl(data, poster) : undefined} onError={fail} />
      </div>
      {!!anchors.length && <div className="gc-moments" aria-label="实录时间点">
        {anchors.map(i => <button key={i.id} onClick={() => {
          if (video.current) video.current.currentTime = (i.at_ms - item.at_ms) / 1000;
        }} title={"定位到 " + i.title}>
          <time>{clockTime(i.at_ms - item.at_ms).split(".")[0]}</time>{i.title}
        </button>)}
      </div>}
    </>;
  }
  if (item.kind === "audio") return <div className="gc-screen"><div className="gc-audio">
    <Icon name="audio" size={42} /><strong>{item.title}</strong>
    <audio controls preload="metadata" src={media} aria-label={item.title} onError={fail} />
  </div></div>;
  return <div className="gc-screen">
    {item.focus && !full ? <Frame item={item} media={media} fail={fail} /> :
      <ZoomableImage className="gc-photo" src={media} alt={item.title} onError={fail} />}
    {item.focus && <button className="gc-btn gc-toggle" onClick={() => setFull(!full)}>
      <Icon name="expand" size={14} />{full ? "看局部" : "看全图"}
    </button>}
  </div>;
}

export function JumpToRecord({ data, item }: { data: Capture; item: CaptureItem }): JSX.Element | null {
  const [params] = useSearchParams();
  const link = replayLink(params, data, item);
  return link ? <Link className="gc-jump" to={link}><Icon name="play" size={14} />回看这一刻</Link> : null;
}

export function ContinuityPanel({ data, item }: { data: Capture; item: CaptureItem }): JSX.Element | null {
  const [params] = useSearchParams();
  const context = data.continuity;
  const [batch, key] = item.id.split("/");
  if (!context || batch !== context.batch || item.superseded || item.issue) return null;
  const action = context.actions[key];
  const shots = context.adaptation?.links[key];
  const trial = trialLinks(params.get("drama") || "", context);
  if (!action && !shots?.length) return null;
  return <section className="gc-continuity" aria-label="实机与改编对照">
    {action && <>
      <h3>动作关键帧</h3>
      <div className="gc-moment-strip">
        {action.moments.map(moment => {
          const path = [data.folder, "continuity", batch, moment.file].join("/");
          const url = replayLink(params, data, { ...item, at_ms: moment.at_ms });
          return <figure key={moment.frame}>
            <ZoomableImage src={mediaUrl(path, parseInt(moment.sha256.slice(0, 12), 16))} alt={moment.label} />
            <figcaption>{moment.label}
              {url && <Link title={"回看原片 · " + moment.label} to={url}>{clockTime(moment.at_ms)}</Link>}
            </figcaption>
          </figure>;
        })}
      </div>
      <p>{action.note}</p>
    </>}
    {shots?.length && trial ? <div className="gc-related">试片对应镜头
      {shots.map(shot => <Link key={shot} to={params.get("deck") === "game" && context?.adaptation
        ? reviewHref(params.get("drama")!, "board", { scene: context.adaptation.scene, shot }) : trial.shot(shot)}><Icon name="play" size={13} />{shot}</Link>)}
    </div> : null}
  </section>;
}
