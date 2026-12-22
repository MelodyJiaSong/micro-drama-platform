import { useMemo, useState, type MutableRefObject } from "react";
import { filmIndexAt, type FilmChapter, type FilmItem, type PreviewNotes } from "../lib/episodePreview";
import "./StoryboardFeedback.css";

type Props = {
  notes: PreviewNotes;
  master: MutableRefObject<HTMLMediaElement | null>;
  now: number;
  setNow: (seconds: number) => void;
  // Omit for the offline player. Opening a local file never depends on browser storage.
  storageId?: string;
};

const stamp = (t: number): string => {
  const n = Math.round(t * 1000);
  return Math.floor(n / 60000) + ":" + String(Math.floor(n / 1000) % 60).padStart(2, "0")
    + "." + String(n % 1000).padStart(3, "0");
};

function exposures(items: FilmItem[], chapters: FilmChapter[] = []) {
  const names = new Map(chapters.map(ch => [ch.id, ch.title || ch.id]));
  return items.flatMap(item => {
    const scene = names.size > 1 && item.chapter ? (names.get(item.chapter) ?? item.chapter) + " · " : "";
    const times = [item.t, ...(item.frames ?? []).map(f => f.t).filter(t => t > item.t && t < item.end)];
    return times.map((t, index) => ({
      ...item, t, label: scene + item.title + (times.length > 1 ? " · 画面 " + (index + 1) : ""),
    }));
  });
}

function restore(key: string): Record<string, string> {
  if (key) {
    try {
      const raw: unknown = JSON.parse(sessionStorage.getItem(key) || "{}");
      if (raw && typeof raw === "object" && Object.values(raw).every(x => typeof x === "string")) {
        return raw as Record<string, string>;
      }
    } catch { /* Storage can be disabled. Keep editing in memory. */ }
  }
  return {};
}

/** Notes belong to a cut and an exposure, even when the same still returns later in one shot. */
export function StoryboardFeedback({ notes, master, now, setNow, storageId }: Props): JSX.Element | null {
  const rows = useMemo(() => exposures(notes.items ?? [], notes.chapters), [notes.items, notes.chapters]);
  const key = storageId ? "storyboard-feedback:" + storageId : "";
  const [comments, setComments] = useState(() => restore(key));
  const [open, setOpen] = useState(false);
  const [stored, setStored] = useState(!!key);
  const current = rows[filmIndexAt(now, rows)];
  if (!current) return null;
  const done = rows.filter(row => comments[row.t]?.trim());
  const pause = (target?: number): void => {
    const player = master.current;
    if (!player) return;
    player.pause();
    if (target != null) player.currentTime = target;
    setNow(player.currentTime);
  };
  const change = (value: string): void => {
    const draft = { ...comments, [current.t]: value };
    setComments(draft);
    if (key) {
      try {
        sessionStorage.setItem(key, JSON.stringify(draft));
        setStored(true);
      } catch { setStored(false); }
    }
  };
  const download = (): void => {
    const title = notes.title || "有声故事板";
    const text = done.map(row => stamp(row.t) + "　" + row.label + "\n" + comments[row.t].trim());
    const contents = "\uFEFF《" + title + "》试片反馈\n" + (notes.eyebrow || "") + "\n\n" + text.join("\n\n");
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([contents], { type: "text/plain;charset=utf-8" }));
    link.download = title + "_试片意见.txt";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 2000);
  };
  return <>
    <button type="button" className="sr-comment" aria-expanded={open}
      onClick={() => { if (!open) pause(); setOpen(!open); }}>
      {open ? "收起意见" : "写本镜意见"}{!open && done.length > 0 ? "（" + done.length + "）" : ""}
    </button>
    {open && <div className="sr-feedback">
      <div><b>{current.label}</b> <code>{stamp(current.t)}</code> <span>{current.subtitle}</span></div>
      <textarea aria-label="本镜意见" rows={3} value={comments[current.t] ?? ""} onFocus={() => pause()}
        placeholder="这一帧的画面、对白或节奏，想保留或改动什么？" onChange={e => change(e.target.value)} />
      {done.length > 0 && <div className="sr-annotated">已写
        {done.map(row => <button key={row.t} type="button" aria-pressed={row.t === current.t}
          title={row.label} onClick={() => pause(row.t + .001)}>{stamp(row.t)}</button>)}
      </div>}
      <div className="sr-export"><small>{stored ? "在此标签页暂存" : "仅在当前页面暂存"}，离开前请导出。意见不会自动提交。</small>
        <button type="button" disabled={!done.length} onClick={download}>导出意见（{done.length}）</button>
      </div>
    </div>}
  </>;
}
