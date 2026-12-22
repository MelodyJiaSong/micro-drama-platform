import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useSearchParams } from "react-router-dom";
import { useFileChanges } from "../../lib/fileEvents";
import { activeFilter, capturePerson, DECISIONS, fetchCapture, fetchCasting, handoff, STATUS, surfaceItems, type Capture, type CaptureView, type Change } from "../../lib/gameCapture";
import { CaptureGuide, type DocumentName } from "./CaptureGuide";
import { CaptureNavigation } from "./CaptureNavigation";
import { CastingGallery } from "./CastingGallery";
import { CaptureViewer } from "./CaptureViewer";
import { ReviewActions } from "./ReviewActions";
import { Icon } from "./Icon";
import "./gameCapture.css";

interface Integration {
  embedded?: boolean;
  onCapture?: (drama: string, data: Capture) => void;
}

export default function GameCapturePage(props: Integration = {}): JSX.Element {
  const [params] = useSearchParams();
  const drama = params.get("drama") ?? "";
  const scene = params.get("scene");
  if (props.embedded && scene && params.get("view") === "casting") {
    return <CastReview key={drama + "/" + scene} drama={drama} scene={scene} />;
  }
  return <Workspace {...props} key={JSON.stringify([drama, scene])} drama={drama} scene={scene} />;
}

function CastReview({ drama, scene }: { drama: string; scene: string }) {
  const [params, setParams] = useSearchParams();
  const [data, setData] = useState<Awaited<ReturnType<typeof fetchCasting>>>();
  const [error, setError] = useState("");
  const [version, setVersion] = useState(0);
  const reload = () => setVersion(v => v + 1);
  useFileChanges(drama, paths => {
    if (paths.some(p => p === "*" || p.endsWith("/casting/" + scene + "/index.json"))) reload();
  });
  useEffect(() => {
    let live = true;
    setError("");
    void fetchCasting(drama, scene).then(next => {
      if (live) setData(next);
    }).catch(e => { if (live) setError(String(e)); });
    return () => { live = false; };
  }, [drama, scene, version]);
  if (error) return <p role="alert">{error} <button onClick={reload}>重试</button></p>;
  if (!data) return <p role="status">正在核对选角照片…</p>;
  const who = data.casting.roles.find(r => r.character === params.get("who"))?.character ?? "";
  const select = (view: string, person: string) => setParams({ drama, deck: "game", scene, view,
    ...(person ? { who: person } : {}) });
  return <div className="gc gc-embedded" lang="zh-Hans">
    <section className="gc-main"><div className="gc-content">
      <CastingGallery key={data.casting.folder} data={data.casting} scene={data.scene} who={who}
        chooseRole={role => select("casting", role)} openSource={name => select("items", name)} />
    </div></section>
  </div>;
}

function Workspace({ drama, scene, embedded, onCapture }: Integration & { drama: string; scene: string | null }): JSX.Element {
  const [params, setParams] = useSearchParams();
  const [data, setData] = useState<Capture | null>(null);
  const panel = params.get("panel");
  const tab = panel === "guide" || panel === "prompt" ? panel : null;
  const setTab = (name: DocumentName | null): void => {
    const next = new URLSearchParams(params);
    if (name) next.set("panel", name);
    else next.delete("panel");
    setParams(next, { replace: true });
  };
  const [copied, setCopied] = useState<"ok" | "failed" | null>(null);
  const [message, setMessage] = useState("");
  const [error, setError] = useState("");
  const [drawer, setDrawer] = useState(false);
  const main = useRef<HTMLElement>(null);
  const menu = useRef<HTMLButtonElement>(null);
  const [saving, setSaving] = useState(false);
  const request = useRef(0);
  const refresh = useCallback(async (): Promise<void> => {
    const id = ++request.current;
    try {
      const result = await fetchCapture(drama, scene);
      if (request.current === id) {
        setData(result);
        setError("");
      }
    } catch (err) {
      if (request.current === id) setError((err as Error).message);
    }
  }, [drama, scene]);
  useEffect(() => {
    void refresh();
    return () => { request.current++; };
  }, [refresh]);
  useFileChanges(drama || null, paths => {
    if (!saving && paths.some(p => p === "*" || p.includes("/game_capture/") ||
      (p.includes("/characters/_internal/casting/") && p.endsWith("/index.json")))) void refresh();
  });
  useEffect(() => {
    if (copied !== "ok" && !message) return;
    const timer = setTimeout(() => { setCopied(null); setMessage(""); }, 3200);
    return () => clearTimeout(timer);
  }, [copied, message]);

  useEffect(() => {
    if (!data || !embedded) return;
    onCapture?.(drama, data);
    if (!scene) {
      const next = new URLSearchParams(params);
      next.set("scene", data.scene.id);
      setParams(next, { replace: true });
    }
  }, [embedded, data, onCapture, drama, scene, params, setParams]);
  const change: Change = async (action, target, note = "") => {
    if (!data || saving) return false;
    setSaving(true);
    setError("");
    const id = ++request.current;
    try {
      const result = await fetchCapture(drama, data.scene.id, { action, target, note, revision: data.revision });
      if (id !== request.current) return false;
      setData(result);
      setMessage(action === "ingest" ? target + " 已入库" : "已保存 · " + DECISIONS[action]);
      if (action === "ingest") setParams({ drama, scene: data.scene.id, view: "items", ...(embedded ? { deck: "game" } : {}) });
      return true;
    } catch (err) {
      setError((err as Error).message);
      return false;
    } finally {
      setSaving(false);
    }
  };
  if (!data) return <div className="gc-loading" role={error ? "alert" : "status"}>
    <Link to={"/drama?drama=" + encodeURIComponent(drama)}>返回剧首页</Link>　{error || "正在读取游戏素材…"} {error && <button className="gc-btn" onClick={() => void refresh()}>重试</button>}
  </div>;

  const prompt = handoff(data, drama);
  const copy = async (): Promise<void> => {
    try {
      await navigator.clipboard.writeText(prompt);
      setCopied("ok");
    } catch {
      setTab("prompt");
      setCopied("failed");
    }
  };
  const historical = data.status === "approved" && data.scene.id !== data.scenes.at(-1)?.id;
  const filter = activeFilter(params, data);
  const casting = filter.view === "casting" ? data.casting : null;
  const close = (): void => {
    setDrawer(false);
    if (drawer) menu.current?.focus();
  };
  const select = (view: CaptureView, category = "", who = ""): void => {
    const next = new URLSearchParams({ drama, scene: data.scene.id, view });
    if (embedded) next.set("deck", "game");
    if (category) next.set("category", category);
    if (who) next.set("who", who);
    setParams(next);
    close();
    if (main.current) main.current.scrollTop = 0;
  };
  const complete = data.checks.filter(c => c.covered).length;
  const captured = data.checks.filter(c => c.count > 0).length;
  return <div className={embedded ? "gc gc-embedded" : "gc"} lang="zh-Hans">
    <a href="#capture-preview" className="skip-link">跳到本场预览</a>
    {!embedded && <CaptureNavigation data={data} drama={drama} select={select} filter={filter} open={drawer} close={close} />}
    <section className="gc-main" id="capture-preview" ref={main}>
      <div className="gc-content">
        <header className="gc-top gc-row">
          <div className="gc-crumb">
            {!embedded && <button className="gc-btn gc-menu" aria-controls="gc-sidebar" aria-expanded={drawer}
              ref={menu} onClick={() => setDrawer(true)}><Icon name="menu" />目录</button>}
            {data.scene.chapter && <>{data.scene.chapter}<Icon name="next" size={13} /></>}
            {data.place}<Icon name="next" size={13} /><b>{data.scene.id}</b>
          </div>
          {casting ? <div className="gc-actions">
            {!embedded && <button className="gc-btn" onClick={() => select("items")}><Icon name="grid" />实机素材</button>}
          </div> : <div className="gc-actions">
            <button className="gc-btn gc-icon" title="刷新素材" aria-label="刷新素材" onClick={() => void refresh()} disabled={saving}><Icon name="refresh" /></button>
            <button className="gc-btn" onClick={() => setTab("guide")}><Icon name="book" />采集规范</button>
            <button className="gc-btn gc-primary" onClick={() => void copy()}><Icon name={copied === "ok" ? "tick" : "copy"} />
              {copied === "ok" ? "已复制提示词" : "复制采集提示词"}
            </button>
          </div>}
        </header>
        {data.casting_issue && <div role="status" className="gc-error">{data.casting_issue}</div>}
        {casting ? <>
          {error && <div className="gc-error" role="alert">{error}<button className="gc-btn" onClick={() => void refresh()}>刷新</button></div>}
          <CastingGallery key={casting.folder} data={casting} scene={data.scene} who={filter.who}
            chooseRole={role => select("casting", "", role)} openSource={name => {
              const refs = surfaceItems(data, "items").filter(item => capturePerson(item) === name);
              const source = refs.find(item => item.category === "role") ?? refs.find(item => item.kind === "dialogue") ?? refs[0];
              select("items", source?.category, name);
            }} />
        </> : <>
        <div className="gc-title gc-row">
          <div><h1>{data.scene.title}</h1><span className="gc-state" data-status={data.status}>{STATUS[data.status]}</span></div>
          <small>{data.map_ref}</small>
        </div>
        <div className="gc-scope">
          <p><b>起</b>{data.start}</p><p><b>止</b>{data.stop}</p>
        </div>
        {error && <div className="gc-error" role="alert">{error}<button className="gc-btn" onClick={() => void refresh()}>刷新</button></div>}
        {message && <div className="gc-saved" role="status">{message}</div>}
        {data.pending && data.status !== "approved" && <div className="gc-inbox gc-row">
          检测到新批次 {data.next_batch}，确认清单和媒体写完后再入库。
          <button className="gc-btn" disabled={saving} onClick={() => void change("ingest", data.next_batch)}>{saving ? "检查中…" : "检查并入库"}</button>
        </div>}
        {data.continuity_issue && <div role="status" className="gc-error">{data.continuity_issue}</div>}
        <CaptureViewer embedded={embedded} data={data} change={change} saving={saving} filter={filter} reset={() => select("items")}>
          <div className="gc-panel">
            <div className="gc-row"><h2>采集清单</h2><small>实采 {captured} 类 · 核对 {complete} / {data.checks.length}</small></div>
            <progress aria-label="清单覆盖" value={complete} max={data.checks.length} />
            <details className="gc-checks">
              <summary>采集范围与缺项说明</summary>
              {data.checks.map(c => <div key={c.id}>
                <b>{c.label} · {c.count} 件{!c.covered && " · 未齐"}</b>
                <p>{c.skip || c.hint}</p>
                {c.views.map(v => <p className="gc-orientation" key={v.subject}>
                  <strong>{v.subject}</strong>　{v.seen.join("、") || "未采"}
                  {!!v.missing.length && <span>缺{v.missing.join("、")} · {v.reason || "待补或说明"}</span>}
                </p>)}
              </div>)}
            </details>
            {!data.items.length && !data.scene_note ? <p className="gc-tip">本场采完后交给你审阅，确认前不进下一场。</p> :
              !historical && <ReviewActions data={data} change={change} saving={saving} />}
          </div>
        </CaptureViewer>
        <div className="gc-foot gc-row">
          <span>{data.game} · {data.edition} · {data.scene.id}</span>
          <button onClick={() => setTab("prompt")}>查看交接提示词<Icon name="next" size={14} /></button>
        </div>
        {!!(data.history.length || data.batches.length) && <details className="gc-log">
          <summary>批次与审阅记录 · {data.batches.length} 批 / {data.history.length} 条意见</summary>
          {[...data.batches].reverse().map(b => <p key={b.id}><b>{b.id}</b> · {b.source}<br />停点　{b.resume} {b.limits && <><br />局限　{b.limits}</>}</p>)}
          {[...data.history].reverse().map((f, i) => <p key={i}><b>{f.target || "整场"} · {DECISIONS[f.action]}</b>　{f.note}<br />
            {new Date(f.date).toLocaleString("zh-CN")}</p>)}
        </details>}
        </>}
      </div>
    </section>
    {tab && <CaptureGuide data={data} prompt={prompt} tab={tab} select={setTab} close={() => setTab(null)} copy={() => void copy()} copied={copied} />}
  </div>;
}
