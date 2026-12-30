import { useEffect, useMemo, useRef, useState, type ReactNode, type RefObject } from "react";
import { useSearchParams } from "react-router-dom";
import { mediaUrl } from "../api";
import { clock, generationPrompt, type PreviewNotes, type SeedanceGroup, type SeedanceInput } from "../lib/episodePreview";
import "./SeedanceReview.css";

function assetUrl(file: SeedanceInput): string {
  return mediaUrl(file.path, parseInt(file.sha256.slice(0, 12), 16));
}

type Inspection = { file: SeedanceInput; use: string };

function FileView({ file, use, close }: Inspection & { close: () => void }): JSX.Element {
  const dialog = useRef<HTMLDialogElement>(null);
  const [failed, setFailed] = useState(false);
  const url = assetUrl(file);
  const name = file.path.split("/").pop();
  useEffect(() => {
    const el = dialog.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return <dialog ref={dialog} className="sd-file" onCancel={close} aria-label={file.name}
    onClick={e => { if (e.target === e.currentTarget) close(); }}>
    <div>
      <header><strong>{file.tag} · {file.name}</strong>
        <button type="button" onClick={close} autoFocus>关闭</button></header>
      {failed ? <p role="alert">原文件加载失败，请检查素材路径。</p>
        : file.kind === "image" ? <img alt={file.name} src={url} onError={() => setFailed(true)} />
        : file.kind === "video" ? <video src={url} controls playsInline autoPlay muted onError={() => setFailed(true)} />
        : <audio controls src={url} onError={() => setFailed(true)} />}
      <p><strong>{use}</strong> · {file.role}</p>
      <footer><a href={url} download={name}>下载原件 · {name}</a>
        <span>{file.width && file.height ? file.width + " × " + file.height + " · " : ""}
          {file.seconds ? file.seconds.toFixed(2) + " 秒 · " : ""}{(file.bytes / 1048576).toFixed(2)} MB</span></footer>
      <details><summary>文件路径与校验值</summary><code>{file.path}<br />SHA-256　{file.sha256}</code></details>
    </div>
  </dialog>;
}

function Prompt({ group, index, expanded }: { group: SeedanceGroup; index: number; expanded?: boolean }): JSX.Element {
  const [copy, setCopy] = useState("复制全文");
  const text = generationPrompt(group);
  return <details className="sd-prompt" open={expanded}>
    <summary>本组完整 Prompt · {group.shots.length} 镜</summary>
    <div className="sd-tools">
      <button type="button" onClick={async () => {
        try { await navigator.clipboard.writeText(text); setCopy("已复制"); }
        catch { setCopy("请手动复制"); }
      }}>{copy}</button>
      <button type="button" onClick={() => {
        const link = document.createElement("a");
        link.href = URL.createObjectURL(new Blob([text], { type: "text/plain;charset=utf-8" }));
        link.download = group.id + "-prompt.txt";
        link.click();
        window.setTimeout(() => URL.revokeObjectURL(link.href), 30000);
      }}>下载 TXT</button>
    </div>
    <div className="sd-text"><p>{group.prefix}</p>
      {group.shots.map(s => <p key={s.item} className={s.item === index + 1 ? "sd-highlight" : undefined}>{s.text}</p>)}
      <p>{group.suffix}</p>
    </div>
  </details>;
}

function ShotChecks({ notes, group }: { notes: PreviewNotes; group: SeedanceGroup }): JSX.Element {
  const row = Array.isArray(notes.validation) ? notes.validation.find(v => v.id === group.id && v.sha256 === group.promptSha256) : undefined;
  if (!Array.isArray(row?.checks) || !row.checks.length)
    return <p className="sd-help">本版暂无匹配的自动核验记录。</p>;
  const pending = row.checks.filter(check => check.status !== "passed").length;
  return <details className="sd-verification">
    <summary>输入核验 · {pending ? pending + " 项待复核" : "已核对 " + row.checks.length + " 项"}</summary>
    <ul>{row.checks.map(check => <li key={check.label}>
      <strong>{check.label}</strong> · {check.status === "passed" ? "通过" : check.reason || "待复核"}
    </li>)}</ul>
  </details>;
}

type Props = {
  notes: PreviewNotes;
  current: number;
  master: RefObject<HTMLMediaElement>;
  seek: (t: number) => void;
  children: ReactNode;
  paired?: boolean;
};

export function SeedanceReview({ notes, current, master, seek, children, paired }: Props): JSX.Element {
  const [params, setParams] = useSearchParams();
  const [inspection, setInspection] = useState<Inspection>();
  const [trial, setTrial] = useState("");
  const resume = useRef(false);
  const plan = notes.seedance;
  const isDrama = params.get("path")?.startsWith("ai_videos/");
  const usage = plan?.visualUsage;
  const previewHashes = useMemo(() => new Set(
    Object.values(usage ?? {}).filter(entry => entry?.referenceUse === "preview-only").map(entry => entry.sha256)
  ), [usage]);
  if (!plan) return <>{children}</>;
  const details = params.get("view") === "seedance";
  const geometry = paired && params.get("view") === "geometry";
  const items = notes.items ?? [];
  const primary = plan.groups.find(g => g.shots.some(s => s.item === current + 1));
  const group = primary?.alternatives?.find(g => g.id === trial) ?? primary;
  const shot = group?.shots.find(s => s.item === current + 1);
  const local = group?.space?.localReferences ?? [];
  const declared = (input: SeedanceInput, expected: "preview-only" | "generation-reference"): boolean => {
    const entry = usage?.[input.path];
    return !!entry?.purpose && entry.referenceUse === expected && entry.sha256 === input.sha256 && entry.kind === input.kind;
  };
  const hasConflict = (g: SeedanceGroup) => !!usage && (g.space?.localReferences?.some(f => !declared(f, "preview-only")) ||
    g.inputs.some(f => previewHashes.has(f.sha256) || (f.kind !== "audio" && !declared(f, "generation-reference"))));
  const conflict = group && hasConflict(group);
  const heading = !usage ? (isDrama ? "原清单参考" : "待上传文件") : conflict ? "用途待核对" : "生成参考";
  const list = params.get("view") === "inputs";
  const scene = params.get("scene") ?? "";
  const chapters = notes.chapters ?? [];
  const boarded = notes.kind === "storyboard" && !!notes.video && !!chapters.length;
  const sceneTitle = (c: typeof chapters[number]): string =>
    c.id.toUpperCase() + " · " + (boarded ? c.title.replace(/^s\d+\s*·\s*/i, "") : c.title);
  const toggle = (mode: "review" | "geometry" | "seedance" | "inputs"): void => {
    const next = new URLSearchParams(params);
    if (mode === "inputs") {
      master.current?.pause();
      next.delete("shot");
      if (boarded) next.delete("scene");
      else if (items[current]?.chapter) next.set("scene", items[current].chapter);
    }
    if (mode !== "review") next.set("view", mode);
    else next.delete("view");
    setParams(next, { replace: true });
  };
  const inspect = (file: SeedanceInput, use: string): void => {
    resume.current = !!master.current && !master.current.paused;
    master.current?.pause();
    setInspection({ file, use });
  };
  const close = (): void => {
    setInspection(undefined);
    if (resume.current) void master.current?.play().catch(() => undefined);
  };
  const jump = (idx: number): void => {
    const target = items[idx];
    if (!target) return;
    const keepPaused = boarded && master.current?.paused;
    seek(target.t);
    if (keepPaused) master.current?.pause();
  };
  const reviewFromList = (idx: number): void => {
    const item = items[idx];
    if (!item || !master.current) return;
    const next = new URLSearchParams(params);
    next.set("view", "seedance");
    if (item.chapter) next.set("scene", item.chapter);
    if (item.shot) next.set("shot", item.shot);
    master.current.pause();
    master.current.currentTime = item.t + 0.05;
    setParams(next, { replace: true });
    requestAnimationFrame(() => master.current?.scrollIntoView?.({ block: "center" }));
  };
  const geometryButton = paired && <button type="button" aria-pressed={!!geometry} onClick={() => toggle("geometry")}>几何走位</button>;
  const refTime = shot?.referenceTime;
  const mismatch = !notes.sha256 || plan.cutSha256 !== notes.sha256;
  return <>
    <div className="sd-switch" role="group" aria-label="预览模式">
      <button type="button" aria-pressed={!list && !details && !geometry} onClick={() => toggle("review")}>{boarded ? "故事板预览" : paired ? "电影预演" : "完整预览"}</button>
      {!boarded && geometryButton}
      <button type="button" aria-pressed={details} onClick={() => toggle("seedance")}>{boarded ? "Seedance 逐场逐镜审看" : "Seedance 镜头与参考"}</button>
      {boarded && geometryButton}
      <button type="button" aria-pressed={list} onClick={() => toggle("inputs")}>逐镜输入清单</button>
      {paired && !mismatch && refTime != null && items[current] &&
        refTime >= items[current].t && refTime < items[current].end &&
        <button type="button" onClick={() => {
          if (!master.current) return;
          master.current.pause();
          master.current.currentTime = refTime;
        }}>定格本镜参考帧</button>}
      <span>{paired ? (details ? "本镜提示词与参考原件" : geometry ? "同机位对照 · 上传范围见本镜清单" : "仅供审看 · 不上传") : null}
        {paired && " · "}{items.length} 镜 · {plan.groups.length} 个生成组</span>
    </div>
    {list && <div className="sd-list" aria-label="逐镜输入清单">
      {mismatch ? <p role="alert">资料包与当前剪辑版本不一致，已停用旧资料。</p> : <>
        <div className="sd-list-nav">
          <label className="sd-select">场次<select value={scene} onChange={e => {
            const next = new URLSearchParams(params);
            next.delete("shot");
            if (e.target.value) next.set("scene", e.target.value);
            else next.delete("scene");
            setParams(next, { replace: true });
          }}>
            <option value="">{boarded ? "全部场次" : "整集"} · {items.length} 镜</option>
            {chapters.map(c => <option key={c.id} value={c.id}>{sceneTitle(c)}</option>)}
          </select></label>
          <span>{plan.model} · {plan.format} · 拟提交输入，未上传</span>
        </div>
        {scene && !items.some(i => i.chapter === scene) && <p role="alert">本场没有镜头，请重新选择场次。</p>}
        {items.map((item, index) => {
          if (scene && item.chapter !== scene) return null;
          const main = plan.groups.find(g => g.shots.some(s => s.item === index + 1));
          const title = item.title.replace(/^st\d+\s*·\s*/i, "");
          return <section className="sd-pane sd-shot" key={index} aria-label={item.title}>
            <header><b>{item.chapter?.toUpperCase()} · {item.shot ?? index + 1}</b>
              <strong>{title}</strong>
              {boarded && <button type="button" className="sd-jump" onClick={() => reviewFromList(index)}>定位到本镜</button>}
              <time>{clock(item.t)} – {clock(item.end)}</time></header>
            {!main ? <p role="alert">本镜缺少生成资料。</p> : [main, ...main.alternatives ?? []].map((g, variant) => {
              const warn = hasConflict(g);
              const label = warn ? "用途待核对" : isDrama && !usage ? "原清单参考，未分用途" : "拟用参考";
              return <div key={g.id} className="sd-shot-body">
                <div>
                  <p>{variant ? "备选 · " : ""}{g.id} · 生成 {g.seconds} 秒{g.shots.length > 1 && " · 合并生成，高亮本镜"}</p>
                  {boarded && <ShotChecks notes={notes} group={g} />}
                  {g.shots.some(s => s.item === index + 1 && s.text.trim())
                    ? <Prompt group={g} index={index} expanded /> : <p role="alert">本镜缺少 Prompt。</p>}
                </div>
                <div>
                  <p>{label} · 图片 {g.inputs.filter(f => f.kind === "image").length}　视频 {g.inputs.filter(f => f.kind === "video").length}　音频 {g.inputs.filter(f => f.kind === "audio").length}</p>
                  {warn && <p role="alert">素材用途或版本冲突，不能直接出片。</p>}
                  {!g.inputs.length && (g.textOnly ? <p>纯文本生成</p> : <p role="alert">缺少参考文件。</p>)}
                  <div className="sd-input-grid">{g.inputs.map(f => <article key={f.path}>
                    <button type="button" onClick={() => inspect(f, label)}>
                      {f.kind === "image" ? <img src={assetUrl(f)} alt={f.name} loading="lazy" />
                        : f.kind === "video" ? <video src={assetUrl(f)} muted playsInline preload="metadata" /> : null}
                      <b>{f.tag} · {f.name}</b>
                    </button>
                    {f.kind === "audio" && <audio src={assetUrl(f)} controls preload="none" />}
                    <small>{f.role}</small>
                    <a href={assetUrl(f)} download={f.path.split("/").pop()}>下载原件 · {f.path.split("/").pop()}</a>
                  </article>)}</div>
                </div>
              </div>;
            })}
          </section>;
        })}
      </>}
    </div>}
    <div hidden={list} className={details ? "sd-layout sd-open" : "sd-layout"}>
      {children}
      {details && <aside className="sd-pane" aria-label="Seedance 镜头与参考">
        {mismatch ? <p role="alert">资料包与当前剪辑版本不一致，已停用旧资料。</p>
        : !group || !shot?.text.trim() || (!group.inputs.length && !group.textOnly)
          ? <p role="alert">本镜缺少生成资料。</p> : <>
          <div className="sd-context"><span>{plan.model} · {plan.format}</span><b>只读预览</b></div>
          {boarded ? <div className="sd-picker">
            <label className="sd-select">场次<select aria-label="审看场次" value={items[current].chapter}
              onChange={e => jump(items.findIndex(item => item.chapter === e.target.value))}>
              {chapters.map(c => <option key={c.id} value={c.id}>{sceneTitle(c)} · {items.filter(item => item.chapter === c.id).length} 镜</option>)}
            </select></label>
            <label className="sd-select">镜头<select aria-label="审看镜头" value={current} onChange={e => jump(Number(e.target.value))}>
              {items.map((item, i) => item.chapter === items[current].chapter &&
                <option key={i} value={i}>{item.shot || "镜 " + (i + 1)} · {item.title} · {clock(item.t)}</option>)}
            </select></label>
          </div> : <label className="sd-select">生成组
            <select value={primary?.id} onChange={e => {
              const first = plan.groups.find(g => g.id === e.target.value)?.shots[0];
              if (first) jump(first.item - 1);
            }}>{plan.groups.map(g => <option key={g.id} value={g.id}>{g.id} · {g.title} · {g.seconds} 秒</option>)}</select>
          </label>}
          <div className="sd-cursor">
            <button type="button" disabled={current <= 0} onClick={() => jump(current - 1)}>上一镜</button>
            <b>第 {current + 1} 镜 · {clock(items[current].t)}–{clock(items[current].end)}</b>
            <button type="button" disabled={current + 1 === items.length} onClick={() => jump(current + 1)}>下一镜</button>
          </div>
          {boarded ? <>
            <p className="sd-review-id">{group.id} · 生成 {group.seconds} 秒 · 拟用原件 {group.inputs.length} 项</p>
            <ShotChecks key={group.id} notes={notes} group={group} />
          </> : <h3>本镜 Prompt</h3>}
          {primary?.alternatives?.length ? <label className="sd-select">同镜试拍
            <select aria-label="同镜试拍" value={group.id} onChange={e => setTrial(e.target.value)}>
              {[primary, ...primary.alternatives].map(v =>
                <option key={v.id} value={v.id}>{v.title}</option>)}
            </select>
          </label> : null}
          {!boarded && <p className="sd-line">{shot.text}</p>}
          <Prompt key={group.id} group={group} index={current} expanded={boarded} />
          <h3>{boarded && !conflict ? "拟用原件" : heading} · {group.inputs.length}</h3>
          {conflict && <p role="alert">素材用途缺失、版本不符或预览与上传冲突，不能直接出片。</p>}
          <div className="sd-files">
            {group.inputs.map(input => <button type="button" key={input.path} title={input.role}
              onClick={() => inspect(input, heading)} aria-label={input.tag + " " + input.name}>
              {input.kind === "image" ? <img alt="" src={assetUrl(input)} />
                : <span className="sd-av">▶ {input.kind === "video" ? "动作" : "声音"} {input.seconds?.toFixed(1)}s</span>}
              <span>{input.tag}<br />{input.name}{usage && <small>{input.role}</small>}</span>
            </button>)}
          </div>
          <p className="sd-help">{!group.inputs.length ? "纯文本生成，本组无参考文件。" : isDrama && !usage
            ? "原清单未分用途。可查看原件，重新出片须先登记。"
          