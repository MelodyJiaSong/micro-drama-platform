import { useEffect, useRef } from "react";
import { Link } from "react-router-dom";
import { capturePerson, GAME_CAPTURE_ROUTE, surfaceItems, trialLinks, type Capture, type CaptureFilter,
  type CaptureView, type Scene } from "../../lib/gameCapture";
import { Icon } from "./Icon";

type Props = {
  data: Capture; drama: string; filter: CaptureFilter; open: boolean;
  select: (view: CaptureView, category?: string, who?: string) => void;
  close: () => void;
};

function hierarchy(data: Capture): Map<string, Map<string, Scene[]>> {
  const chapters = new Map<string, Map<string, Scene[]>>();
  for (const scene of data.scenes) {
    const chapter = scene.chapter || "未分关卡";
    const place = scene.place || (scene.id === data.scene.id ? data.place : "") || "未分地点";
    if (!chapters.has(chapter)) chapters.set(chapter, new Map());
    const places = chapters.get(chapter)!;
    if (!places.has(place)) places.set(place, []);
    places.get(place)!.push(scene);
  }
  return chapters;
}

function SceneFilters({ data, select, filter }: Pick<Props, "data" | "filter" | "select">): JSX.Element {
  const current = surfaceItems(data, "items");
  const { view, category, who } = filter;
  return <div className="gc-filters">
    {data.casting && <>
      <button data-view="casting" aria-pressed={view === "casting" && !who}
        data-parent={view === "casting" && !!who} onClick={() => select("casting")}>
        <Icon name="person" />人物试镜<span>{data.casting.roles.reduce((n, r) => n + r.options.length, 0)}</span>
      </button>
      {view === "casting" && <div className="gc-people">
        {data.casting.roles.map(r => <button key={r.character} aria-pressed={who === r.character}
          onClick={() => select("casting", "", r.character)}>{r.name}<span>{r.options.length}</span></button>)}
      </div>}
    </>}
    <button aria-pressed={view === "items" && !category} data-view="items" onClick={() => select("items")}>
      <Icon name="grid" />本场素材<span>{current.length}</span>
    </button>
    {data.checks.map(check => {
      const selected = view === "items" && category === check.id;
      const group = current.filter(i => i.category === check.id);
      const people = new Map<string, number>();
      if (check.views.length || check.kind === "dialogue") {
        for (const item of group) {
          const name = capturePerson(item);
          if (name) people.set(name, (people.get(name) || 0) + 1);
        }
      }
      const issue = group.some(i => i.issue || i.decision === "retake");
      const icon = check.views.length ? "person" : check.id === "music" ? "music" : check.kind;
      return <div className="gc-filter-group" key={check.id}>
        <button aria-pressed={selected && !who} data-category={check.id} data-parent={selected && !!who}
          title={check.skip || check.hint} onClick={() => select("items", check.id)}>
          <Icon name={icon} />{check.label}
          <span className={issue ? "gc-warn" : undefined}>{issue ? "需补采" : check.skip ? "未发生" : check.count}</span>
        </button>
        {selected && people.size > 1 && <div className="gc-people">
          {[...people].map(([name, count]) => <button key={name} aria-pressed={who === name} data-person={name}
            onClick={() => select("items", check.id, name)}>{name}<span>{count}</span></button>)}
        </div>}
      </div>;
    })}
  </div>;
}

export function CaptureNavigation({ data, drama, select, filter, open, close }: Props): JSX.Element {
  const nav = useRef<HTMLElement>(null);
  const trial = trialLinks(drama, data.continuity);
  useEffect(() => {
    if (open) nav.current?.focus();
    nav.current?.querySelector<HTMLElement>('[aria-pressed="true"]')?.scrollIntoView?.({ block: "nearest" });
  }, [open, filter.view, filter.category, filter.who]);
  const secondary = [
    ["retakes", "待补采", "retake"], ["past", "已替换", "history"], ["examples", "取景参考", "image"],
  ] as const;
  return <>
    {open && <button className="gc-shade" onClick={close} aria-label="收起导航" />}
    <nav id="gc-sidebar" className="gc-sidebar" aria-label="游戏关卡与素材" data-open={open} ref={nav}
      tabIndex={-1} onKeyDown={e => { if (e.key === "Escape") close(); }}>
      <div className="gc-brand">
        <div className="gc-row">
          <Link to={"/drama?drama=" + encodeURIComponent(drama)}><Icon name="previous" />AI Video · 返回剧首页</Link>
          <button className="gc-menu gc-icon gc-btn" onClick={close} aria-label="关闭目录"><Icon name="close" /></button>
        </div>
        <div className="gc-brand-name"><Icon name="mark" size={35} />
          <div><strong>{data.game}</strong><small>{data.edition} · 游戏素材库</small></div>
        </div>
      </div>
      <div className="gc-tree">
        <h2>关卡与场景</h2>
        {[...hierarchy(data)].map(([chapter, places]) => (
          <details key={chapter} open={[...places.values()].some(group => group.some(s => s.id === data.scene.id))}>
            <summary><Icon name="next" size={15} />{chapter}</summary>
            {[...places].map(([place, scenes]) => <details className="gc-place" key={place}
              open={scenes.some(s => s.id === data.scene.id)}>
              <summary><Icon name="next" size={15} /><Icon name="room" />{place}</summary>
              {scenes.map(scene => scene.id === data.scene.id ?
                <details className="gc-current" key={scene.id} open>
                  <summary aria-current="page"><Icon name="next" size={14} /><b>{scene.id}</b>{scene.title}</summary>
                  {trial && <div className="gc-trial" aria-label="本场改编">
                    <Link to={trial.play}><Icon name="play" />有声试片</Link>
                    <Link to={trial.board}><Icon name="grid" />故事板</Link>
                    <Link to={trial.play + "&focus=design"}><Icon name="person" />造型与空景</Link>
                    <Link to={trial.dry}><Icon name="music" />听对白</Link>
                  </div>}
                  <SceneFilters data={data} filter={filter} select={select} />
                </details> :
                <Link key={scene.id} className="gc-scene-link"
                  to={GAME_CAPTURE_ROUTE + "?" + new URLSearchParams({ drama, scene: scene.id })}>
                  <b>{scene.id}</b>{scene.title}
                </Link>)}
            </details>)}
          </details>
        ))}
        <div className="gc-aux">
          <h2>本场审阅</h2>
          {secondary.map(([key, label, icon]) => {
            const total = surfaceItems(data, key).length;
            if (!total && key !== "retakes" && filter.view !== key) return null;
            return <button key={key} data-view={key} aria-pressed={filter.view === key} onClick={() => select(key)}>
              <Icon name={icon} />{label}<span>{total}</span>
            </button>;
          })}
        </div>
      </div>
    </nav>
  </>;
}
