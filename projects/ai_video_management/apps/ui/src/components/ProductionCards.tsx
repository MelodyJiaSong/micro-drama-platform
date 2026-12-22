import { Link, Navigate, useSearchParams } from "react-router-dom";
import { useEffect, useRef, useState } from "react";
import { reviewHref } from "../lib/reviewNavigation";
import { mediaUrl } from "../api";
import { assetSections, cardHref, type AssetCard, type Continuity } from "../lib/continuity";
import { AssetFiles, ExtractViews } from "./AssetFiles";
import { VoiceComparison } from "./VoiceComparison";
import "./ProductionCards.css";

interface Props { drama: string; book: Continuity; onChange?: () => void }
type Picture = AssetCard["images"][number];
export function ProductionCards({ drama, book, onChange }: Props) {
  const [params] = useSearchParams();
  if (params.get("deck") === "library") return <Library onChange={onChange} key={params.toString()} book={book} drama={drama} />;
  const group = book.groups.find(g => g.id === params.get("deck"));
  const id = params.get("id");
  const selected = group?.cards.find(c => c.id === id);
  // Card IDs stay stable when locations are regrouped. Keep saved links and the tree in sync.
  if (id && group?.kind === "background" && !selected) {
    const owner = book.groups.find(g => g.kind === group.kind && g.cards.some(c => c.id === id));
    if (owner) {
      const next = new URLSearchParams(params);
      next.set("deck", owner.id);
      return <Navigate replace to={{ search: next.toString() }} />;
    }
  }
  const card = selected ?? group?.cards[0];
  if (!group || !card) return <p role="alert">此分类没有可用资料，请从左栏切换。</p>;
  return <Detail onChange={onChange} key={card.id} drama={drama} book={book} card={card} section={group.name} />;
}

function Library({ drama, book, onChange }: Props) {
  const [params] = useSearchParams();
  const [query, setQuery] = useState("");
  const kind = params.get("kind"), group = params.get("group");
  const sections = assetSections(book).filter(section => !kind || section.kind === kind);
  const groups = sections.flatMap(section => section.groups.filter(g => !group || g.id === group));
  const cards = groups.flatMap(g => g.cards);
  const videos = cards.reduce((n, c) => n + Number(!!c.audition) + Number(!!c.previousAudition) + (c.trials?.takes.length ?? 0), 0);
  const page = useRef<HTMLElement>(null);
  useEffect(() => {
    const main = page.current?.closest("main");
    if (main) main.scrollTop = 0;
  }, []);
  const visible = groups.map(g => ({ ...g, cards: g.cards.filter(c => [c.name, c.role, c.casting?.label, c.summary, c.id, g.name,
    ...c.lines?.map(l => l.text) ?? []].join(" ").toLowerCase().includes(query.trim().toLowerCase())) })).filter(g => g.cards.length);
  const title = group ? groups[0]?.name : kind ? sections[0]?.title : "资产库";
  return <article ref={page} className="pc-page pc-library">
    <header className="pc-top"><div>{book.title}　/　资产库</div>
      <small>{cards.length} 项{videos > 0 ? "　·　" + videos + " 条人物试镜" : ""}</small>
    </header>
    <div className="pc-head"><h1>{title}</h1>
      <input type="search" aria-label="搜索本组资产" placeholder="搜人物、道具、地点或台词" value={query}
        onChange={event => setQuery(event.target.value)} />
    </div>
    {kind === "characters" && !group && cards.some(c => c.latest || c.audition) &&
      <details className="pc-files-panel"><summary>批量处理</summary>
        <ExtractViews directory={drama + "/2_世界观人设/characters"} onChange={onChange} />
      </details>}
    {!visible.length && <p role="status">没有匹配的资产，请换个关键词。</p>}
    {visible.map(g => <section key={g.id}>
      <h2>{g.name}<small>{g.cards.length} 项</small></h2>
      <div className={"pc-grid pc-grid-" + g.kind}>{g.cards.map(card => {
        const cover = g.kind === "characters" ? card.images.find(img => img.label === "正面") : null;
        return <Link to={cardHref(drama, g.id, card.id)} className="pc-tile" key={card.id}>
          <div>{card.images.length ? <img loading="lazy" src={mediaUrl((cover ?? card.images[0]).path)} alt="" /> :
            <div className="pc-empty">暂无主图</div>}
            {card.trials ? <span>▶　{card.trials.takes.filter(t => !t.archived).length} 条新试镜</span> :
              card.audition && <span>▶　{card.audition.seconds} 秒{card.voiceTest?.chosen && " · " + card.voiceTest.chosen}</span>}
          </div>
          <strong>{card.name}</strong>
          <small>{g.kind === "characters" ? [card.role, card.lines?.length ? card.lines.length + " 句对白" : ""].filter(Boolean).join(" · ") :
            [card.role, card.plans?.length ? "含规划图" : card.images.length + " 张参考"].join(" · ")}</small>
        </Link>;
      })}</div>
    </section>)}
  </article>;
}

function TrialReels({ name, trials, archived = false }: {
  name: string; trials: NonNullable<AssetCard["trials"]>; archived?: boolean;
}) {
  const takes = trials.takes.filter(t => Boolean(t.archived) === archived);
  if (!takes.length) return null;
  return <section className="pc-trials" aria-label={archived ? "往期原声试镜" : "Seedance 原声试镜"}>
    <div className="pc-reels">
      {takes.map(t => <figure key={t.code}>
        <video aria-label={name + "试镜 " + t.code} controls playsInline preload="metadata" src={mediaUrl(t.path)} />
        <figcaption><strong>{t.code}</strong>{t.label}<small>{t.seconds} 秒</small></figcaption>
      </figure>)}
    </div>
    <div className="pc-sound">
      <small>Seedance 同期原声　·　9:16</small>
      <h2>同词试镜</h2>
      <p>“{trials.text}”</p>
      <h2>只听声音</h2>
      {takes.map(t => <label key={t.code}>
        {t.code}　{t.label}
        <audio controls preload="metadata" aria-label={t.code + " 原声"} src={mediaUrl(t.audio)} />
      </label>)}
    </div>
  </section>;
}

function Detail({ drama, book, card, section, onChange }: Props & { card: AssetCard; section: string }) {
  const [index, setIndex] = useState(0);
  const [view, setView] = useState(0);
  const study = card.studies?.groups[view] ?? card.studies?.groups[0];
  const [paired, setPaired] = useState(false);
  const [source, setSource] = useState(0);
  const [replaying, setReplaying] = useState(false);
  const [zoom, setZoom] = useState<Picture | null>(null);
  const modal = useRef<HTMLDialogElement>(null);
  const page = useRef<HTMLElement>(null);
  const active = card.images[index];
  const actual = card.sources[source];
  const cards = book.groups.flatMap(g => g.cards.map(c => ({ ...c, href: cardHref(drama, g.id, c.id) })));
  const here = cards.findIndex(c => c.id === card.id);
  const lookup = (target: string) => cards.find(c => c.id === target);
  useEffect(() => {
    const main = page.current?.closest("main");
    if (main) main.scrollTop = 0;
  }, []);
  const picture = (p: Picture, raw = false) =>
    <button className={"pc-image" + (raw ? " pc-raw" : "")} onClick={() => { setZoom(p); modal.current?.showModal(); }}
      aria-label={"放大" + p.label}><img src={mediaUrl(p.path)} alt={p.label} /></button>;
  function gallery(pictures: Picture[], value: number, choose: (value: number) => void) {
    if (pictures.length < 2) return null;
    return <div className="pc-options">{pictures.map((p, i) =>
      <button key={p.path} aria-pressed={i === value} onClick={() => choose(i)}>{p.label}</button>)}</div>;
  }
  const choice = card.voiceTest?.takes.find(t => t.code === card.voiceTest?.chosen);
  const original = card.audition && <section className="pc-actor" aria-label="人物试镜">
      <video aria-label={card.name + "试镜"} controls playsInline preload="metadata"
        src={mediaUrl(card.audition.path)} />
      <strong>{card.audition.label}</strong>
      <small>9:16　·　{card.audition.seconds} 秒　·　同期原声{choice && "（未配 " + choice.code + "）"}</small>
      <p>“{card.audition.text}”</p>
    </section>;
  const earlier = <>
    {card.duet && <div className="pc-options pc-modes">
      <button aria-pressed={!paired} onClick={() => setPaired(false)}>独白试音</button>
      <button aria-pressed={paired} onClick={() => setPaired(true)}>{card.duet.title}</button>
    </div>}
    {card.audio?.length ? <section className="pc-audio" aria-label="试音">
      {card.audio.map(track => <div key={paired ? track.paired : track.path}><strong>{track.label}</strong>
        <audio controls preload="metadata" aria-label={track.label} src={mediaUrl(paired && track.paired ? track.paired : track.path)} />{!paired && <p>{track.text}</p>}</div>)}
    </section> : null}
    {paired && card.duet && <div className="pc-duet">{picture({ label: card.duet.title, path: card.duet.image })}<div>{card.duet.lines.map(line => <p key={line}>{line}</p>)}</div></div>}
  </>;
  return <article ref={page} className="pc-page" onPlayCapture={event => {
    page.current?.querySelectorAll<HTMLMediaElement>("audio,video").forEach(media => {
      if (media !== event.target && !media.paused) media.pause();
    });
  }}>
    <header className="pc-top">
      <div>{book.title}　/　{section}</div><small>{here + 1} / {cards.length}</small>
    </header>
    <div className="pc-head">
      <h1>{card.name}<span>{card.role}</span></h1>
      {card.casting && <Link className="pc-primary" to={reviewHref(drama, "game", {
        scene: card.casting.scene, view: "casting", who: card.casting.character,
      })}>{card.casting.label}</Link>}
      {card.lines?.length ? <small>{card.lines.length} 句对白</small> : null}
    </div>
    {card.studies && study && <section aria-label={card.studies.title} className="pc-studies">
      <h2>{card.studies.title}<small>仅供审看 · 未加入生成包</small></h2>
      <p>{card.studies.note}</p>
      {card.studies.groups.length > 1 && <div className="pc-options" role="group" aria-label="对照角度与表情">
        {card.studies.groups.map((g, i) => <button key={g.label} aria-pressed={study === g}
          onClick={() => setView(i)}>{g.label}</button>)}
      </div>}
      <div className="pc-study-grid" data-count={study.pictures.length}>
        {study.pictures.map(p => <figure key={p.path}>
          {picture(p)}<figcaption>{p.label}</figcaption>
        </figure>)}
      </div>
    </section>}
    {card.trials && <TrialReels name={card.name} trials={card.trials} />}
    <div className={card.audition && !card.trials ? "pc-screen" : undefined}>
    {!card.trials && original}
    <div className="pc-visuals">
    {choice && <section className="pc-sound" aria-label="已选声线">
      <strong>试剪在用　{choice.code} · {choice.label}</strong>
      {card.lines?.map(line => line.audio && <div className="pc-clip" key={line.scene + line.shot}>
        <Link to={reviewHref(drama, "board", { scene: line.scene, shot: line.shot })}>
          <small>第 {line.scene.slice(1)} 场 · 第 {line.shot.slice(2)} 镜</small>{line.text}
        </Link>
        <audio aria-label={choice.code + " " + line.shot} controls preload="metadata" src={mediaUrl(line.audio)} />
      </div>)}
    </section>}
    {card.trials?.takes.some(t => t.archived) && <details className="pc-old-audio" onToggle={e => {
      if (!e.currentTarget.open) {
        e.currentTarget.querySelectorAll<HTMLMediaElement>("audio,video").forEach(el => {
          if (!el.paused) el.pause();
        });
      }
    }}>
      <summary>往期同词试镜 · {card.trials.takes.filter(t => t.archived).map(t => t.code).join(" / ")}</summary>
      <TrialReels name={card.name} trials={card.trials} archived />
    </details>}
    {card.screenTestAudio && <section className="pc-audio" aria-label="定妆原声">
        <div><strong>{card.audition?.label} · 同期声</strong>
          <audio controls preload="metadata" aria-label="定妆同期声" src={mediaUrl(card.screenTestAudio)} />
        </div>
    </section>}
    {card.voiceOptions && <section aria-label="候选声线">
      <h3>同词试音 · 待选</h3>
      <p>{card.voiceOptions.text}</p>
      <div className="pc-audio">
        {card.voiceOptions.takes.map(t => <div key={t.path}>
          <strong>{t.label}</strong>
          <audio controls preload="metadata" aria-label={t.label} src={mediaUrl(t.path)} />
        </div>)}
      </div>
      <div className="pc-clip">
        <strong>按顺序连听</strong>
        <audio controls preload="metadata" aria-label="按顺序连听" src={mediaUrl(card.voiceOptions.playlist)} />
      </div>
    </section>}
    {card.previousAudition ?
      <details className="pc-old-audio" onToggle={e => {
        if (!e.currentTarget.open) e.currentTarget.querySelectorAll<HTMLMediaElement>("audio,video")
          .forEach(el => { if (!el.paused) el.pause(); });
      }}>
        <summary>对比旧版试镜与试音</summary>
        <div className="pc-screen">
          <section className="pc-actor">
            <video aria-label={card.name + "旧版试镜"} controls playsInline preload="none" src={mediaUrl(card.previousAudition.path)} />
            <strong>{card.previousAudition.label}</strong>
            <p>“{card.previousAudition.text}”</p>
          </section>
          {earlier}
        </div>
      </details>
    : card.trials || choice ? <details className="pc-old-audio">
      <summary>{choice ? "对比其他声线与原声" : "初选试镜与早期试音"}</summary>
      <div className={card.trials ? "pc-screen" : undefined}>
        {card.trials && original}
        <div>{card.voiceTest && <VoiceComparison test={card.voiceTest} />}{earlier}</div>
      </div>
    </details> : card.voiceTest ? <>
      <VoiceComparison test={card.voiceTest} />
      <details className="pc-old-audio"><summary>早期试音与对戏</summary>{earlier}</details>
    </> : card.screenTestAudio && card.audio?.length ?
      <details className="pc-old-audio"><summary>定妆前试音</summary>{earlier}</details> : earlier}
    {active && <div className={"pc-view" + (card.pins || !actual ? " pc-pano" : "")}>
      <section>
        <h2>{active.label}<small>点图放大</small></h2>
        <div className="pc-stage">
          {picture(active)}
          {index === 0 && card.pins?.map(pin => {
            const to = lookup(pin.target);
            return to && <Link key={pin.target} to={to.href} className="pc-pin"
              style={{ left: pin.x + "%", top: pin.y + "%" }}>{pin.title}</Link>;
          })}
        </div>
        {gallery(card.images, index, setIndex)}
        <p>{card.summary}</p>
      </section>
      {actual ? <section>
        <h2>实机对照<small>{actual.label}</small></h2>
        {actual.replay && replaying
          ? <video className="pc-replay" controls playsInline preload="auto" aria-label={"实机回看 " + actual.label}
              key={actual.path} src={mediaUrl(actual.replay.video)}
              onLoadedMetadata={event => { event.currentTarget.currentTime = actual.replay!.time; }} />
          : picture(actual, true)}
        {gallery(card.sources, source, setSource)}
        {actual.replay && <div className="pc-options">
          <button type="button" aria-pressed={replaying} onClick={() => setReplaying(!replaying)}>
            {replaying ? "返回实机截图" : "从此处回看实机"}
          </button>
        </div>}
        <p>{card.evidence}</p>
      </section> : null}
    </div>}
    </div>
    </div>
    <AssetFiles card={card} onChange={onChange} />
    {card.lines?.length ? <details className="pc-lines">
      <summary>逐句对白 · {card.lines.length}</summary>
      {card.lines.map(line => <div key={line.scene + line.shot} className={line.audio && !choice ? "pc-clip" : undefined}>
        <Link to={reviewHref(drama, "board", { scene: line.scene, shot: line.shot })}>
          <small>{line.scene.toUpperCase()}　{line.shot}</small><span>{line.text}</span>
        </Link>
        {line.audio && !choice && <audio controls preload="none" aria-label={card.name + " " + line.scene + " " + line.shot}
          src={mediaUrl(line.audio)} />}
      </div>)}
    </details> : null}
    {card.plans?.length ? <section><h2>空间与机位</h2>
      <div className="pc-plans">{card.plans.map(plan => <div key={plan.path}>{picture(plan)}<p>{plan.label}</p></div>)}</div>
    </section> : null}
    {!!card.related.length && <nav className="pc-related" aria-label="关联资料"><strong>相关卡片</strong>
      {card.related.map(key => { const to = lookup(key); return to && <Link key={key} to={to.href}>{to.name}</Link>; })}</nav>}
    <section>
      <h2>{card.shots.length ? "关联分镜" : "储备资料 · 暂未入镜"}<small>{card.shots.length || ""}</small></h2>
      <div className="pc-shots">{card.shots.map(s => <Link to={reviewHref(drama, "board", { scene: s.scene, shot: s.shot })}
        key={s.scene + s.shot}><img loading="lazy" src={mediaUrl(s.image)} alt="" />{s.scene.toUpperCase()}　{s.title}</Link>)}</div>
    </section>
    <dialog aria-label="查看原图" className="pc-dialog" ref={modal} onClick={e => { if (e.target === modal.current) modal.current.close(); }}>
      <div><strong>{zoom?.label}</strong><button onClick={() => modal.current?.close()}>关闭　×</button></div>
      {zoom && <img src={mediaUrl(zoom.path)} alt={zoom.label} />}
    </dialog>
  </article>;
}
