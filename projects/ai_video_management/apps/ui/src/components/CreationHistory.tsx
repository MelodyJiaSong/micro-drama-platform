import { useCallback, useEffect, useState } from "react";
import { fetchCreationHistory, mediaUrl, queryJimeng, type CreationHistoryItem } from "../api";
import { ApiError } from "../types";
import { toolArtifactUrl } from "../lib/toolWorkbench";
import { VoiceAuditions } from "./VoiceAuditions";

const MODEL_NAMES: Record<string, string> = {
  "seed_audio_1.5": "SeedAudio 1.5", seed_audio: "SeedAudio 1.0", eleven_v4: "ElevenLabs v4",
};

const STATES: Record<string, string> = { completed: "已完成", failed: "生成失败", running: "生成中", unknown: "结果待确认", pending: "待连接或提交" };
const playOnly = (current: HTMLMediaElement): void => {
  document.querySelectorAll<HTMLMediaElement>(".creation-history audio, .creation-history video").forEach(media => { if (media !== current) media.pause(); });
};

export function CreationHistory({ mode, model = "" }: { mode: string; model?: string }): JSX.Element {
  const [items, setItems] = useState<CreationHistoryItem[]>([]);
  const [total, setTotal] = useState(0);
  const [completed, setCompleted] = useState(0);
  const [offset, setOffset] = useState(0);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");
  const [loading, setLoading] = useState(true);
  const [version, setVersion] = useState(0);
  const [search, setSearch] = useState("");
  const [auditions, setAuditions] = useState(mode === "audio");
  const refresh = useCallback(() => setVersion(v => v + 1), []);
  useEffect(() => {
    let live = true;
    const load = async (): Promise<void> => {
      try {
        const data = await fetchCreationHistory(mode, offset, search, auditions, model);
        if (live) { setItems(data.items); setTotal(data.total); setCompleted(data.completed ?? 0); setError(""); }
      } catch { if (live) setError("历史记录加载失败，请刷新重试。"); }
      finally { if (live) setLoading(false); }
    };
    void load();
    const timer = setInterval(() => { if (!document.hidden) void load(); }, 5000);
    return () => { live = false; clearInterval(timer); };
  }, [mode, model, offset, version, search, auditions]);

  const check = async (item: CreationHistoryItem): Promise<void> => {
    setBusy(item.id); setError("");
    try { await queryJimeng(item.mode, item.id, 0, true); refresh(); }
    catch (err) { setError(err instanceof ApiError && typeof err.detail?.message === "string" ? err.detail.message : "查询暂未成功，可稍后查询同一作品。"); }
    finally { setBusy(""); }
  };

  return <section id="creation-history" className="creation-history" aria-label="生成历史">
    <header><h2>{mode === "audio" ? "样例试听" : "生成历史"} <small>{model ? (MODEL_NAMES[model] ?? model) + " · " : ""}{total} 件作品 · {completed} 件已完成</small></h2><button onClick={refresh}>{mode === "audio" ? "刷新样例" : "刷新历史"}</button></header>
    <div className="history-filters"><label>搜索作品{mode === "audio" ? " / 音色" : ""}<input value={search} onChange={e => { setSearch(e.target.value); setOffset(0); }} placeholder={mode === "audio" ? "音色名称、ID 或提示词" : "提示词"} /></label>
      {mode === "audio" && <label>查看范围<select value={auditions ? "samples" : "all"} onChange={e => { setAuditions(e.target.value === "samples"); setOffset(0); }}><option value="samples">默认样例</option><option value="all">全部生成作品</option></select></label>}</div>
    {error && <p role="alert">{error}</p>}
    {loading && <p role="status">正在加载历史记录…</p>}
    {!loading && !error && total === 0 && <p className="history-empty">还没有此类型的生成记录，作品生成后会保存在这里。</p>}
    {auditions ? <VoiceAuditions items={items} /> : <div className="history-grid">{items.map(item => <article key={item.id} className="history-card">
      <header><span>{STATES[item.state] ?? "结果待确认"}</span><time dateTime={new Date(item.created_at * 1000).toISOString()}>{new Date(item.created_at * 1000).toLocaleString("zh-CN")}</time></header>
      {item.voice_name && <h3>{item.voice_name} <small>· {item.voice_id?.slice(-6)}</small></h3>}
      {item.model && <small>{MODEL_NAMES[item.model] ?? item.model}</small>}
      {item.state === "failed" && <p className="tool-error">{item.failure || "服务端未提供失败原因。"}</p>}
      {item.collection !== "voice-auditions-v1" && <p className="history-prompt">{item.prompt || "历史作品（未保存提示词）"}</p>}
      {item.artifacts.map(artifact => {
        const url = artifact.path ? mediaUrl(artifact.path) : toolArtifactUrl({ submit_id: artifact.submit_id ?? item.id, name: artifact.name, kind: artifact.kind as "image" | "video" | "audio" });
        return <div className="history-media" key={artifact.name}>
          {artifact.kind === "image" && <a href={url} target="_blank" rel="noreferrer" aria-label="查看大图"><img src={url} alt={item.prompt || "历史图片"} loading="lazy" /></a>}
          {artifact.kind === "video" && <video src={url} controls preload="none" onPlay={event => playOnly(event.currentTarget)} />}
          {artifact.kind === "audio" && <audio src={url} controls preload="metadata" onPlay={event => playOnly(event.currentTarget)} />}
          <a href={url} download={artifact.name}>下载{artifact.kind === "image" ? "图片" : artifact.kind === "video" ? "视频" : "音频"}</a>
        </div>;
      })}
      {item.artifacts.length === 0 && <p className="history-empty">{item.state === "completed" ? "本地媒体缺失，暂时无法预览。" : "尚无可预览的文件。"}</p>}
      {item.mode !== "image" && item.state !== "failed" && item.state !== "pending" && (item.state !== "completed" || !item.artifacts.length) &&
        <button disabled={Boolean(busy)} onClick={() => void check(item)}>{busy === item.id ? "正在查询…" : "查询进度 / 获取结果"}</button>}
      <details><summary>作品详情</summary>{item.voice_id && <p>音色 ID：{item.voice_id}</p>}<p>作品编号：{item.id}</p></details>
    </article>)}</div>}
    {!auditions && total > 12 && <nav aria-label="历史分页"><button disabled={offset === 0} onClick={() => setOffset(v => Math.max(0, v - 12))}>上一页</button><span>{Math.floor(offset / 12) + 1} / {Math.ceil(total / 12)}</span><button disabled={offset + 12 >= total} onClick={() => setOffset(v => v + 12)}>下一页</button></nav>}
  </section>;
}
