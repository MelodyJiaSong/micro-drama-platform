import { useState } from "react";
import { DECISIONS, type Capture, type CaptureItem, type Change, type Decision } from "../../lib/gameCapture";
import { Icon } from "./Icon";

export function ReviewActions({ data, item, change, saving }: {
  data: Capture; item?: CaptureItem; change: Change; saving: boolean;
}): JSX.Element {
  const [editing, setEditing] = useState<"retake" | "approve" | null>(null);
  const [revision, setRevision] = useState("");
  const [note, setNote] = useState("");
  const start = (action: "retake" | "approve"): void => {
    setRevision(data.revision);
    setEditing(action);
  };
  const changed = editing !== null && revision !== data.revision;
  const submit = async (action: Decision): Promise<void> => {
    if (changed) return;
    if (await change(action, item?.id || "", note.trim())) {
      setEditing(null);
      setNote("");
    }
  };
  const batch = data.batches.at(-1);
  return <section className="gc-review" aria-label={item ? "单件审阅" : "整场审阅"}>
    {!item && <>
      <h2>整场审阅</h2>
      {data.review_after && <p>本场可预览、保留和补采。请先通过 {data.review_after}，再确认本场。</p>}
      {data.status === "approved" ? <p>本场已通过。下一场等你决定后再开始。</p> :
        data.status === "review" ? <p>请核实对白顺序、人物朝向和声音。通过后仍停在本场。</p> :
          <p>{data.gaps.length ? `未齐　${data.gaps.join("、")}` : ""}{!!data.blocked.length && `　需处理 ${data.blocked.length} 件`}</p>}
      {batch && <details className="gc-limits" open={editing === "approve"}>
        <summary>实机停点与采集局限</summary>
        <p>{batch.resume}</p>{batch.limits && <p>{batch.limits}</p>}
      </details>}
    </>}
    {item?.decision && <p data-decision={item.decision}>已标记{DECISIONS[item.decision]}　{item.feedback}</p>}
    {!item && data.scene_note && <p data-decision={data.status}>整场意见　{data.scene_note}</p>}
    {editing ? <>
      {editing === "approve" && <p>确认所有现用素材和未发生项。确认后仍停在本场。</p>}
      {changed && <p role="alert">素材或意见已更新。请先复制需要保留的备注，取消后重新核对。</p>}
      <textarea value={note} maxLength={1000} rows={2} aria-label={editing === "retake" ? "补采要求" : "整场备注"} autoFocus
        onChange={e => setNote(e.target.value)} placeholder={editing === "retake" ? "具体缺少什么，在哪个位置补采？" : "可选，记录接受的局限或后续提醒"} />
      <div className="gc-actions">
        <button className="gc-btn gc-primary" disabled={saving || changed || (editing === "retake" && !note.trim())} onClick={() => void submit(editing)}>
          {editing === "retake" ? "保存补采要求" : "确认整场通过"}</button>
        <button className="gc-btn" disabled={saving} onClick={() => { setEditing(null); setNote(""); }}>取消</button>
      </div>
    </> : <div className="gc-actions">
      {item ? <button className="gc-btn gc-primary" disabled={saving || !!item.issue || item.decision === "keep"}
        onClick={() => void submit("keep")}><Icon name="tick" />{item.decision === "keep" ? "已保留" : "保留"}</button> :
        data.status !== "approved" && <button className="gc-btn gc-primary" disabled={saving || !!data.review_after || data.status !== "review"}
          onClick={() => start("approve")}><Icon name="tick" />整场通过</button>}
      <button className="gc-btn" disabled={saving} onClick={() => start("retake")}><Icon name="retake" />{item ? "补采" : "整场补采"}</button>
    </div>}
  </section>;
}
