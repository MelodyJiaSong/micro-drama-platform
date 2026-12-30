import { navigationLabel } from "../../lib/navigationLabel";
import { useEffect, useState } from "react";
import { NavLink } from "react-router-dom";
import { EVAL_ROOT, evalRunTime, groupEvalRuns, type EvalRunSummary } from "../../lib/evalSuite";

export function EvalRunNav(): JSX.Element {
  const [runs, setRuns] = useState<EvalRunSummary[] | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    void (async () => {
      const response = await fetch("/api/evals", { signal: controller.signal, cache: "no-store" });
      if (!response.ok) throw new Error("读取运行列表失败");
      const result = await response.json() as { runs: EvalRunSummary[] };
      if (!Array.isArray(result.runs)) throw new Error("运行列表格式无效");
      if (!controller.signal.aborted) setRuns(result.runs);
    })().catch(err => { if (!controller.signal.aborted) setError(err instanceof Error ? err.message : String(err)); });
    return () => controller.abort();
  }, []);
  return <ul className="eval-run-tree" aria-label="按日期排列的运行">
    {error ? <li role="alert">{error}</li> : runs === null ? <li role="status">正在读取运行列表…</li> : runs.length === 0 ? <li>尚无运行记录</li> :
      groupEvalRuns(runs).map(group => <li key={group.date}><details open>
        <summary>{group.date}</summary>
        <ul>{group.runs.map(run => <li key={run.id}><NavLink to={`${EVAL_ROOT}/runner/${encodeURIComponent(run.id)}`} title={navigationLabel(run.id)}>
          <span>{evalRunTime(run.created_at)} · {navigationLabel(run.name)}</span><small>{run.id.slice(0, 8)}</small>
        </NavLink></li>)}</ul>
      </details></li>)}
  </ul>;
}
