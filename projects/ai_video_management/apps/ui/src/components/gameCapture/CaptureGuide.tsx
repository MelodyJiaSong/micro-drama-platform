import { useEffect, useRef } from "react";
import type { Capture } from "../../lib/gameCapture";
import { Renderer } from "../../markdown/renderer";
import { Icon } from "./Icon";

export type DocumentName = "guide" | "prompt";
export function CaptureGuide({ data, prompt, tab, select, close, copy, copied }: {
  data: Capture; prompt: string; tab: DocumentName; select: (tab: DocumentName) => void;
  close: () => void; copy: () => void; copied: "ok" | "failed" | null;
}): JSX.Element {
  const dialog = useRef<HTMLDialogElement>(null);
  useEffect(() => {
    const node = dialog.current!;
    if (node.showModal) node.showModal();
    else node.open = true;
    return () => node.close?.();
  }, []);
  return <dialog className="gc-dialog" ref={dialog} onCancel={close} aria-label="采集与交接"
    onClick={event => { if (event.target === dialog.current) close(); }}>
    <div className="gc-dialog-body">
      <header className="gc-row">
        <div className="gc-tabs">
          <button aria-pressed={tab === "guide"} onClick={() => select("guide")}>采集规范</button>
          <button aria-pressed={tab === "prompt"} onClick={() => select("prompt")}>交接提示词</button>
        </div>
        <button className="gc-btn gc-icon" aria-label="关闭" onClick={close}><Icon name="close" /></button>
      </header>
      {tab === "guide" ?
        <div className="gc-scroll"><Renderer currentPath={data.folder.split("/").slice(0, -2).join("/") + "/README.md"} knownPaths={[]} content={data.guide} /></div> :
        <textarea aria-label="本场采集提示词" readOnly value={prompt} onFocus={event => event.target.select()} />}
      <footer className="gc-row">
        <small role="status">{copied === "failed" ? "浏览器未允许复制。请全选并复制上方文字。" : data.scene.id + " · " + data.scene.title}</small>
        <button className="gc-btn gc-primary" onClick={copy}><Icon name={copied === "ok" ? "tick" : "copy"} />{copied === "ok" ? "已复制" : "复制采集提示词"}</button>
      </footer>
    </div>
  </dialog>;
}
