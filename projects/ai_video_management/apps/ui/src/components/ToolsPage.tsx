import { useEffect, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { fetchTools } from "../api";
import { CREATION_MODES, creationMode, type ToolCatalog } from "../lib/toolWorkbench";
import { CreationStudio } from "./CreationStudio";
import { CodexImageStudio } from "./CodexImageStudio";
import { CreationHistory } from "./CreationHistory";
import "./ToolsPage.css";

export function ToolsPage(): JSX.Element {
  const [catalog, setCatalog] = useState<ToolCatalog | null>(null);
  const [error, setError] = useState("");
  const [voiceModel, setVoiceModel] = useState("");
  const [params] = useSearchParams();
  const mode = creationMode(params);
  useEffect(() => {
    let live = true;
    fetchTools().then(data => { if (live) setCatalog(data); })
      .catch(err => { if (live) setError(String(err)); });
    return () => { live = false; };
  }, []);
  return <section className="tools-page creation-workspace">
    <header className="tools-header"><div><h1>创作工作台</h1><p>把想法变成画面与声音</p></div><span className="workspace-tag">AI 创作</span></header>
    {error && <p role="alert">工作台加载失败：{error}<button onClick={() => window.location.reload()}>重新加载</button></p>}
    {!catalog && !error && <p role="status">正在加载创作工作台…</p>}
    {catalog && CREATION_MODES.map(item => <div key={item.mode} hidden={mode !== item.mode}>
      {item.mode === "image" ? <CodexImageStudio available={catalog.image_available} /> :
        <CreationStudio catalog={catalog} initialMode={item.mode} onModelChange={item.mode === "audio" ? setVoiceModel : undefined} />}
    </div>)}
    {<CreationHistory key={`${mode}-${voiceModel}`} mode={mode} model={mode === "audio" ? voiceModel : ""} />}
  </section>;
}
