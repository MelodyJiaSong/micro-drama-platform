import { useState } from "react";
import { generateCodexImage } from "../api";
import { toolArtifactUrl } from "../lib/toolWorkbench";
import type { CodexImageResult } from "../lib/toolWorkbench";

export function CodexImageStudio({ available }: { available: boolean }): JSX.Element {
  const [prompt, setPrompt] = useState("一只坐在窗边的橘猫，柔和晨光，写实摄影");
  const [aspect, setAspect] = useState("16:9");
  const [transparent, setTransparent] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [result, setResult] = useState<CodexImageResult | null>(null);

  const generate = async (): Promise<void> => {
    setBusy(true); setError("");
    try { setResult(await generateCodexImage(prompt, aspect, transparent)); }
    catch (err) { setError(err instanceof Error ? err.message : String(err)); }
    finally { setBusy(false); }
  };

  return <section className="jimeng-studio codex-image-studio studio-layout">
    <div className="studio-composer"><div className="tool-section-heading"><div><h2>图片生成</h2><p>Codex · 文字生成图片</p></div></div>
    <p className="studio-cost">使用 ChatGPT 订阅额度；实时费用以实际回执为准。</p>
    {!available && <div className="tool-login-warning" role="status">未检测到 Codex CLI。安装并用 <code>codex login</code> 登录后才可生成；即梦出图仍保持禁用。</div>}
    <div className="jimeng-form">
      <label className="jimeng-field-wide"><span>画面提示词</span><textarea rows={5} value={prompt} onChange={event => setPrompt(event.target.value)} /></label>
      <label><span>画幅</span><select value={aspect} onChange={event => setAspect(event.target.value)}>
        {["16:9", "9:16", "1:1", "4:3", "3:4"].map(value => <option key={value}>{value}</option>)}
      </select></label>
      <label className="inline-check"><input type="checkbox" checked={transparent} onChange={event => setTransparent(event.target.checked)} />请求透明背景</label>
    </div>
    <div className="jimeng-action-row"><button className="primary" disabled={!available || !prompt.trim() || busy} onClick={() => void generate()}>
      {busy ? "正在生成一张图片…" : "生成图片"}</button><span>画幅为构图指导；生成可能需要几分钟</span></div>
    </div><div className="studio-results"><header><h2>生成结果</h2><span>当前创作</span></header>
    {!result && <div className="studio-empty" role="status"><span aria-hidden="true">▧</span><h3>{busy ? "正在绘制你的想法…" : "你的作品将在这里出现"}</h3><p>{busy ? "请稍候，图片完成后会显示在这里。" : "描述画面、选择画幅，开始创作第一张图片。"}</p></div>}
    {result && <div className="jimeng-task-card"><h3>图片已保存</h3><img className="codex-result-image" src={toolArtifactUrl({submit_id: result.task_id, name: result.path.split("/").pop()!, kind: "image"})} alt={prompt} />
      <a href={toolArtifactUrl({submit_id: result.task_id, name: result.path.split("/").pop()!, kind: "image"})} download>下载图片</a><details><summary>生成详情</summary><p>{result.path}</p><p>费用：{result.cost}</p></details></div>}
    {error && <div role="alert" className="tool-error"><strong>出图未完成</strong><p>{error}</p><p>若结果未知，请先查原 Codex 会话和生成目录，不要重复提交。</p></div>}
    </div>
  </section>;
}
