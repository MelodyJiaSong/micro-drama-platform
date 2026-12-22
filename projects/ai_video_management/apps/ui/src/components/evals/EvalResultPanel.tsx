import { Link } from "react-router-dom";
import { EVAL_ROOT, EVAL_STATUS, evalCasePath, evalRunDateTime } from "../../lib/evalSuite";
import { useEvalDetails } from "./useEvalDetails";
import { EvalRubric } from "./EvalRubric";
import { EvalRunVerdict } from "./EvalRunVerdict";

export function EvalResultPanel(): JSX.Element {
  const { data, error } = useEvalDetails();
  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p role="status">正在读取评测结果…</p>;
  return <section className="test-case-result" aria-label="本次评测结果">
    <EvalRunVerdict data={data} />
    <EvalRubric key={data.run.id} data={data} />
    <p><Link to={`${EVAL_ROOT}/runner/${encodeURIComponent(data.run.id)}`}>查看 observation 和 measurement</Link> · <Link to={evalCasePath(data.run)}>{data.run.dataset.id === "st2_v1" ? "查看更正后的 ST2 案例" : data.run.dataset.id === "st5_v1" ? "返回案例库" : "查看案例评分标准"}</Link></p>
    <h3>执行依据与评审意见</h3>
    {data.run.trials.map(t => <div className="eval-trial-line" key={t.id}>
      <strong>{t.id}</strong>
      {t.error && <p>执行错误 · {t.error}</p>}
      {t.judgements?.map(j => <details key={j.grader_id}>
        <summary>{j.grader_id} · {j.reviewer || "尚未评审"} · {EVAL_STATUS[j.status] ?? j.status}</summary>
        <p>{j.evidence}</p>
      </details>)}
      <details><summary>原始输出</summary><pre>{t.output ?? "尚无输出"}</pre></details>
    </div>)}
    <h3>历史评分 · 不计入当前判定</h3>
    {data.report.original_gate && <p>原规则历史结果：{EVAL_STATUS[data.report.original_gate]}</p>}
    {data.assessments.map(a => <details key={a.id}>
      <summary>{a.definition.name} v{a.definition.version} · {EVAL_STATUS[a.status]} · {evalRunDateTime(a.created_at)}</summary>
      <p>证据 {a.evidence_id}</p>
      {a.checks.map(c => <p key={c.id}>{c.name} · {c.evidence}</p>)}
    </details>)}
    <p className="test-case-note">执行记录：{data.run.id}</p>
  </section>;
}
