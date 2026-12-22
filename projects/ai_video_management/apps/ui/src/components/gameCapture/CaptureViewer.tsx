import { useEffect, useRef, type ReactNode } from "react";
import { useSearchParams } from "react-router-dom";
import { capturePerson, clockTime, DECISIONS, KINDS, sourceUrl, surfaceItems,
  type Capture, type CaptureFilter, type CaptureItem, type Change } from "../../lib/gameCapture";
import { matchesCapture } from "../../lib/reviewNavigation";
import { CaptureMedia, ContinuityPanel, Frame, JumpToRecord } from "./CaptureMedia";
import { Icon } from "./Icon";
import { ReviewActions } from "./ReviewActions";

const headings = { items: "本场素材", examples: "取景参考", past: "已替换", retakes: "待补采", casting: "人物试镜" };
const directions = ["正面", "侧面", "背面", "左前", "右前", "左后", "右后"];

function FacingSheet({ data, subject, items, selected, choose }: {
  data: Capture; subject: string; items: CaptureItem[]; selected: string; choose: (id: string) => void;
}): JSX.Element | null {
  const faces = directions.map(face => items.find(i =>
    i.subject === subject && i.view === face && !i.issue)).filter((i): i is CaptureItem => !!i);
  if (faces.length < 2) return null;
  return <div className="gc-faces" aria-label={subject + "朝向对照"}>
    {faces.map(it => <button key={it.id} onClick={() => choose(it.id)} aria-pressed={selected === it.id}>
      <span><Frame item={it} media={sourceUrl(data, it)} /></span>{it.view}
    </button>)}
  </div>;
}

export function CaptureViewer({ data, change, saving, filter, reset, children, embedded }: {
  embedded?: boolean;
  data: Capture; change: Change; saving: boolean; filter: CaptureFilter; reset: () => void; children: ReactNode;
}): JSX.Element {
  const [params, setParams] = useSearchParams();
  const { category, who, view } = filter;
  const stage = useRef<HTMLElement>(null);
  const list = useRef<HTMLDivElement>(null);
  const isSample = view === "examples";
  const active = view === "items" || view === "retakes";
  const query = params.get("q") || "";
  const visible = surfaceItems(data, view).filter(i => (!category || i.category === category) &&
    (!who || capturePerson(i) === who) && matchesCapture(i, query));
  const selected = params.get("item");
  const pos = selected ? visible.findIndex(i => i.id === selected) : 0;
  const item = visible[pos];
  const check = data.checks.find(c => c.id === category);
  const facing = check?.views.find(v => v.subject === item?.subject);
  const title = [check?.label || headings[view], who].filter(Boolean).join(" · ");
  const edit = (key: "item" | "q", value: string): void => {
    const search = new URLSearchParams(params);
    search.set("view", view);
    search.delete("at");
    if (key === "q") search.delete("item");
    if (value) search.set(key, value);
    else search.delete(key);
    setParams(search, { replace: true });
  };
  const choose = (id: string): void => {
    edit("item", id);
    if (stage.current && stage.current.getBoundingClientRect().top < 0) stage.current.scrollIntoView?.({ block: "start" });
  };
  useEffect(() => {
    const box = list.current;
    const target = box?.querySelector<HTMLElement>('[aria-pressed="true"]');
    if (!target || !box) return;
    if (target.offsetTop < box.scrollTop || target.offsetTop + target.offsetHeight > box.scrollTop + box.clientHeight)
      box.scrollTop = target.offsetTop - (box.clientHeight - target.offsetHeight) / 2;
  }, [item?.id, view, category, who, query]);

  const searchBox = <div className="gc-search"><label><Icon name="search" /><input type="search" aria-label="搜索当前列表"
    placeholder="搜人物、台词、动作…" value={query} onChange={e => edit("q", e.target.value)} /></label></div>;
  useEffect(() => {
    if (embedded && !query && stage.current) {
      const area = stage.current.closest(".gc-main");
      if (area) area.scrollTop = 0;
    }
  }, [embedded, item?.id, category, view, who, query]);
  return <div className="gc-layout">
    <section className="gc-viewer" ref={stage} aria-label="素材预览">
      <header className="gc-row gc-viewer-top">
        <h2>{title}</h2>
        {embedded && searchBox}
        {visible.length > 1 && item && <div className="gc-nav">
          <button className="gc-btn gc-icon" onClick={() => choose(visible[pos - 1].id)} disabled={pos <= 0} aria-label="上一件"><Icon name="previous" /></button>
          <span>{pos + 1} / {visible.length}</span>
          <button className="gc-btn gc-icon" onClick={() => choose(visible[pos + 1].id)} disabled={pos === visible.length - 1} aria-label="下一件"><Icon name="next" /></button>
        </div>}
      </header>
      {isSample && <div className="gc-notice">已有实录的定位帧，仅供取景参考，不计入本轮采集。</div>}
      {item ? <>
        <CaptureMedia key={item.id + item.sha256 + item.issue} data={data} item={item} />
        <div className="gc-caption">
          <div className="gc-row">
            <h2>{item.title}</h2>
            <div className="gc-clock"><time title="源时码">{clockTime(item.at_ms)}</time>
              {item.end_ms != null && <> – <time>{clockTime(item.end_ms)}</time></>}
              {!isSample && <JumpToRecord data={data} item={item} />}</div>
          </div>
          {item.speaker && <blockquote><strong>{item.speaker}</strong>{item.text}</blockquote>}
          {item.note && <p>{item.note}</p>}
          <ContinuityPanel data={data} item={item} />
          {facing && <>
            <FacingSheet data={data} subject={facing.subject} items={visible} selected={item.id} choose={choose} />
            {facing.reason && <p>{facing.reason}</p>}
          </>}
        </div>
        {!isSample && <p className="gc-meta">{item.id} · {data.checks.find(c => c.id === item.category)?.label} · {KINDS[item.kind]}
          {item.view && " · " + item.view}{item.replaces && " · 替换 " + item.replaces}{item.superseded && " · 旧版只读"}</p>}
        {active && data.status !== "approved" && <ReviewActions key={item.id} data={data} item={item} change={change} saving={saving} />}
        <details className="gc-source"><summary>来源与文件</summary>
          <p>{item.source}</p><p>{data.folder}/{item.file}</p>
          <p>SHA-256 · {item.sha256}</p>
          {!item.issue && <a href={sourceUrl(data, item)} download>下载原文件</a>}
        </details>
      </> : <div className="gc-empty">
        <Icon name={check?.kind ?? "panel"} size={36} />
        <h2>{selected ? "当前列表找不到这件素材" : query ? "没有匹配的素材" :
          check?.skip ? "本场未发生" : view === "retakes" ? "暂无待补采素材" : check?.label || "等待首批素材"}</h2>
        <p>{selected ? "可能已被替换或不在当前筛选范围。" : query ? "换个关键词，或清除筛选条件。" :
          check?.skip || check?.hint || (view === "retakes" ? "单件补采要求和异常文件会列在这里。" :
            "把采集提示词交给游戏会话。首批入库后，可在这里逐件查看并标记补采。")}</p>
        {(selected || category || query || view !== "items") && <button className="gc-btn" onClick={reset}>查看本场全部</button>}
      </div>}
    </section>
    <aside className="gc-right">
      {!embedded && <section className="gc-index" aria-label="素材列表">
        <div className="gc-row"><h2>素材列表</h2><small>{visible.length} 件</small></div>
        {searchBox}
        <div className="gc-listing" ref={list}>
          {visible.map((it, i) => <button key={it.id} aria-label={"查看第" + (i + 1) + "件 · " + it.title}
            data-id={it.id} aria-pressed={it.id === item?.id} onClick={() => choose(it.id)}>
            <span className="gc-thumb">
              {(it.kind === "image" || it.kind === "dialogue") && !it.issue ?
                <Frame media={sourceUrl(data, it)} item={it} /> : <Icon name={it.kind} size={24} />}
            </span>
            <span className="gc-entry">
              <strong>{it.title}</strong>
              <small><time>{clockTime(it.at_ms).split(".")[0]}</time> · {it.speaker || data.checks.find(c => c.id === it.category)?.label || KINDS[it.kind]}
                {(it.issue || it.decision) && <b data-warn={!!it.issue || it.decision === "retake"}>
                  {it.issue ? "异常" : it.decision && DECISIONS[it.decision]}</b>}</small>
              {it.text && <span>{it.text}</span>}
            </span>
          </button>)}
        </div>
      </section>}
      {children}
    </aside>
  </div>;
}
