import { useState } from "react";
import { runTool } from "../api";
import type { ToolDefinition, ToolRunResult } from "../lib/toolWorkbench";

function message(error: unknown): string {
  return error instanceof Error ? error.message : String(error);
}

export function ToolRunPanel({ tool }: { tool: ToolDefinition }): JSX.Element | null {
  const [running, setRunning] = useState(false);
  const [search, setSearch] = useState("");
  const [result, setResult] = useState<ToolRunResult | null>(null);
  const [error, setError] = useState("");
  const actions = tool.actions.filter(action => ["help", "modes", "voices"].includes(action));
  if (!actions.length) return <section className="tool-test-panel"><h2>UI 测试</h2><p className="muted">这是供其他工具导入的 Python 模块，或需要 Blender 等专用环境；没有通用 CLI 测试。可复制上方用法在对应环境运行。</p></section>;

  const execute = async (action: string): Promise<void> => {
    setRunning(true); setError("");
    try { setResult(await runTool(tool.tool_id, action, search)); }
    catch (err) { setError(message(err)); setResult(null); }
    finally { setRunning(false); }
  };

  return <section className="tool-test-panel">
    <h2>UI 测试</h2>
    <p className="muted">只允许预定义动作，不会拼接任意 Shell 命令。帮助测试会启动一次脚本并传入 <code>--help</code>。</p>
    <div className="tool-run-actions">
      {tool.actions.includes("help") && <button disabled={running} onClick={() => void execute("help")}>运行 --help 启动测试</button>}
      {tool.actions.includes("modes") && <button disabled={running} onClick={() => void execute("modes")}>读取即梦能力快照</button>}
      {tool.actions.includes("voices") && <>
        <input aria-label="搜索音色" value={search} onChange={event => setSearch(event.target.value)} placeholder="音色名称或 ID，如 台湾男生" />
        <button disabled={running} onClick={() => void execute("voices")}>离线查询音色</button>
      </>}
    </div>
    {running && <p role="status">正在运行，最长等待 20 秒…</p>}
    {error && <p role="alert" className="tool-error">{error}</p>}
    {result && <div className="tool-run-result">
      <p><strong>退出码：{result.exit_code}</strong> · {result.duration_ms} ms {result.timed_out && "· 已超时停止"}</p>
      {result.result?.modes && <div className="tool-capabilities">
        <h3>能力快照：已支持不等于所有组合均已实测</h3>
        {result.result.modes.map(mode => <article key={mode.mode}>
          <strong>{mode.mode}</strong><span className="tool-status">{mode.status}</span>
          <p>{mode.model_key} · {mode.scope}</p><p>参数：{mode.parameters.join("、")}</p>
        </article>)}
        {!!result.result.known_gaps?.length && <p className="tool-warning">未实现：{result.result.known_gaps.join("；")}</p>}
      </div>}
      {result.result?.voices && <div className="tool-voice-results">
        <p>共 {result.result.count} 个匹配音色；快照 {result.result.snapshot}。目录存在不代表逐一试听通过。</p>
        <div className="tool-voice-table"><table><thead><tr><th>名称</th><th>ID</th><th>适用模型</th></tr></thead><tbody>
          {result.result.voices.map(voice => <tr key={voice.id}><td>{voice.name}</td><td><code>{voice.id}</code></td><td>{voice.supported_model_keys.join("、")}</td></tr>)}
        </tbody></table></div>
      </div>}
      {result.stdout && <><h3>标准输出</h3><pre>{result.stdout}</pre></>}
      {result.stderr && <><h3>错误输出</h3><pre className="tool-stderr">{result.stderr}</pre></>}
    </div>}
  </section>;
}
