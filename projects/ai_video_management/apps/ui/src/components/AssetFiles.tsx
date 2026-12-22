import { useEffect, useState } from "react";
import { extractAllCharacterViews, extractCharacterViews, fetchFile, fetchSubtree, mediaUrl } from "../api";
import type { AssetCard } from "../lib/continuity";
import type { TreeNode } from "../types";
import { ZoomableImage } from "./ZoomableImage";

export function ExtractViews({ file, directory, onChange }: {
  file?: string; directory?: string; onChange?: () => void;
}) {
  const [working, setWorking] = useState(false);
  const [status, setStatus] = useState("");
  async function extract() {
    if (!window.confirm((directory ? "对所有有试镜的人物" : "对这个人物") +
      "重新提取三视图、音轨与片头，会更新现有文件。确认继续吗？")) return;
    setWorking(true);
    try {
      if (directory) {
        const result = await extractAllCharacterViews(directory);
        const total = (state: string) => result.items.filter(item => item.status === state).length;
        setStatus(`完成 ${total("ok")} 人，跳过 ${total("skipped")} 人，失败 ${total("error")} 人。`);
      } else if (file) {
        const result = await extractCharacterViews(file);
        setStatus(`已更新 ${result.views.length} 张视图。`);
      }
      onChange?.();
    } catch (e) { setStatus(String(e)); }
    finally { setWorking(false); }
  }
  return <div className="pc-extract">
    <button type="button" className="pc-primary" disabled={working} onClick={extract}>
      {working ? "提取中…" : directory ? "批量重提三视图与音轨" : "从试镜重提三视图与音轨"}
    </button>
    {status && <small role="status">{status}</small>}
  </div>;
}

function Original({ file }: { file: TreeNode }) {
  const [text, setText] = useState("");
  const readable = /\.(md|txt|json|toml|csv|srt|vtt|yaml|yml)$/i.test(file.path);
  useEffect(() => {
    let live = true;
    if (readable) fetchFile(file.path).then(f => { if (live) setText(f.content); })
      .catch(e => { if (live) setText(String(e)); });
    return () => { live = false; };
  }, [file.path, readable]);
  return <div className="pc-original-preview">
    {file.type === "image" ? <ZoomableImage src={mediaUrl(file.path)} alt={file.name} />
      : file.type === "video" ? <video controls playsInline preload="metadata" src={mediaUrl(file.path)} />
      : file.type === "audio" || /\.(mp3|wav|m4a|ogg|flac)$/i.test(file.name) ? <audio controls src={mediaUrl(file.path)} />
      : readable ? <pre>{text}</pre> : null}
    <a href={readable ? "data:text/plain;charset=utf-8," + encodeURIComponent(text) : mediaUrl(file.path)} download={file.name}>下载原件 · {file.name}</a>
  </div>;
}

function Files({ path }: { path: string }) {
  const [children, setChildren] = useState<TreeNode[]>();
  const [error, setError] = useState("");
  const [open, setOpen] = useState("");
  useEffect(() => {
    let live = true;
    fetchSubtree(path, 1).then(t => { if (live) setChildren(t.children ?? []); })
      .catch(e => { if (live) setError(String(e)); });
    return () => { live = false; };
  }, [path]);
  if (error) return <p role="alert">{error}</p>;
  if (!children) return <small>正在读取…</small>;
  return <div className="pc-files">{children.map(n => {
    const folder = n.type === "directory";
    const label = n.name === "_internal" ? "内部资料（无需阅读）" : n.name === "views" ? "三视图与声样" : n.display_name || n.name;
    return <div key={n.path}>
      <button type="button" aria-expanded={open === n.path} onClick={() => setOpen(open === n.path ? "" : n.path)}>
        {open === n.path ? "▾" : "▸"}　{label}
      </button>
      {open === n.path && (folder ? <Files path={n.path} /> : <Original file={n} />)}
    </div>;
  })}</div>;
}

export function AssetFiles({ card, onChange }: { card: AssetCard; onChange?: () => void }) {
  const [open, setOpen] = useState(false);
  if (!card.origins?.length) return null;
  const video = card.latest || card.audition?.path;
  return <details className="pc-files-panel" onToggle={e => setOpen(e.currentTarget.open)}>
    <summary>原始文件{video ? "与三视图提取" : ""}</summary>
    {open && <>
      {video && <ExtractViews file={video} onChange={onChange} />}
      {card.origins.map(path => card.origins!.length > 1
        ? <details key={path}><summary>{path.split("/").at(-1)?.replace(/^bg\d+_/, "")}</summary><Files path={path} /></details>
        : <Files key={path} path={path} />)}
    </>}
  </details>;
}
