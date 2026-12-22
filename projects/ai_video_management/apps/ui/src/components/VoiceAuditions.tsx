import { useState } from "react";
import { type CreationHistoryItem } from "../api";
import { toolArtifactUrl } from "../lib/toolWorkbench";

const GROUPS = [{ key: "male", label: "男声" }, { key: "female", label: "女声" }, { key: "unknown", label: "未分类" }];

export function VoiceAuditions({ items }: { items: CreationHistoryItem[] }): JSX.Element {
  const [gender, setGender] = useState("all");
  const [profile, setProfile] = useState("default");
  const profiles = Array.from(new Map(items.map(item => [item.sample_profile || "default", item.sample_label || "默认参数"])).entries());
  const selected = items.filter(item => (item.sample_profile || "default") === profile);
  return <div className="voice-auditions">
    {profiles.length > 1 && <label className="voice-gender-filter">参数样例 <select value={profile} onChange={event => setProfile(event.target.value)}>
      {profiles.sort((a, b) => a[0] === "default" ? -1 : b[0] === "default" ? 1 : a[0].localeCompare(b[0])).map(([key, label]) => <option key={key} value={key}>{label}</option>)}
    </select></label>}
    <label className="voice-gender-filter">音色分类 <select value={gender} onChange={event => setGender(event.target.value)}>
      <option value="all">全部音色</option>{GROUPS.map(group => <option key={group.key} value={group.key}>{group.label}</option>)}
    </select></label>
    <div className="voice-columns">{GROUPS.filter(group => gender === "all" || group.key === gender).map(group => {
      const voices = selected.filter(item => (item.voice_gender || "unknown") === group.key)
        .sort((a, b) => (a.voice_name || "").localeCompare(b.voice_name || "", "zh-CN") || (a.voice_id || "").localeCompare(b.voice_id || ""));
      return <section key={group.key} className={`voice-group voice-group-${group.key}`} aria-label={group.label}>
        <h3>{group.label} <small>{voices.length}</small></h3>
        {group.key === "unknown" && voices.length > 0 && <p className="history-empty">中性音色或目录未提供性别标签。</p>}
        {!voices.length && <p className="history-empty">没有匹配的音色</p>}
        {voices.map(item => {
          const artifact = item.artifacts.find(file => file.kind === "audio");
          const url = artifact ? toolArtifactUrl({ submit_id: artifact.submit_id ?? item.id, name: artifact.name, kind: "audio" }) : "";
          return <article className="voice-row" key={item.id}>
            <div className="voice-row-heading"><strong title={`音色 ID：${item.voice_id}`}>{item.voice_name || "未命名音色"}</strong><small>{item.voice_id?.slice(-6)}</small>
              {url && <a href={url} download={artifact?.name} aria-label={`下载${item.voice_name}`}>下载</a>}</div>
            {item.voice_settings?.stability !== undefined && <small>稳定性 {item.voice_settings.stability} · 相似度 {item.voice_settings.similarity_boost}</small>}
            {url ? <audio aria-label={`试听${item.voice_name} ${item.voice_id?.slice(-6)}`} src={url} controls preload="none" onPlay={event => {
              const current = event.currentTarget;
              document.querySelectorAll<HTMLMediaElement>(".creation-history audio, .creation-history video").forEach(media => { if (media !== current) media.pause(); });
            }} /> : <p className="voice-unavailable">{item.state === "failed" ? `生成失败：${item.failure || "服务端未提供原因"}` : "结果待确认，暂无试听"}</p>}
          </article>;
        })}
      </section>;
    })}</div>
  </div>;
}
