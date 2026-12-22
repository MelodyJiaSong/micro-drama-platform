import { imageKinds } from "./EvalAdmission";
import { INDEPENDENT_CASES, EVAL_STATUS, type EvalRunDetails } from "../../lib/evalSuite";

const tasks: Record<string, string> = { detection: "审查检出", production: "制作", acceptance: "产物验收", structure: "JSON 结构", observation: "观察" };
const allowed = ["pass", "fail", "invalid", "not_applicable", "inconclusive"];

export function EvalRunVerdict({ data }: { data: EvalRunDetails }): JSX.Element {
  return <>
    <p className="eval-isolation" role="note">
      <strong>隔离核验 · {data.blind_evaluation?.status === "not_applicable" ? "程序校准" : "未验证"}</strong>
      {data.blind_evaluation?.reason ?? "未提供隔离证明，仅供诊断。"}
    </p>
    <RunScore data={data} />
  </>;
}

function RunScore({data}: {data: EvalRunDetails}): JSX.Element {
  const { report, run } = data;
  const rows = report.decisions;
  const complete = rows.length === run.trials.length && rows.length === report.total && rows.length > 0 &&
    run.trials.every(t => rows.filter(r => r.trial_id === t.id).length === 1) &&
    rows.every(r => allowed.includes(r.status));
  const consistent = complete && allowed.includes(report.gate) &&
    (report.gate !== "pass" || (run.status === "completed" && rows.every(r => r.status === "pass"))) &&
    (report.gate !== "fail" || rows.some(r => r.status === "fail") && rows.every(r => r.status !== "invalid"));
  const status = consistent ? report.gate : "invalid";
  const name = rows[0]?.task;
  const single = run.trials.length === 1 && run.status === "completed" ? run.trials[0] : undefined;
  const paired = single && data.measurements?.length === 1 ? data.measurements[0] : undefined;
  if (paired && !paired.historical && !data.measurement_error && status !== "invalid" &&
      run.target.id === "st2-self-v5" && paired.measurement.task_id === "TC-0004") {
    const result = paired.assessment;
    const actions = new Map(paired.measurement.observations.pragmatic.map(o => [o.predicate, o.value]));
    return <section className={"eval-verdict eval-verdict-" + result.status} aria-label="评测结论">
      <p className="eval-verdict-label">验证器诊断 · 正反例</p>
      <h2>{result.status.toUpperCase()} · {result.score == null ? "证据不足" : result.score + " / 100"}</h2>
      <h3 className="eval-run-name">{run.name}</h3>
      <p>图 B（错误） · {actions.get("action") ?? "未确定"}　图 A（正确） · {actions.get("control_action") ?? "未确定"}</p>
      <p>按两张图的审查原文评分。旧版整轮判定为{EVAL_STATUS[status]}。</p>
    </section>;
  }
  const grade = data.validation_score;
  const people = run.target.id === "inventory-" + run.dataset.id;
  if (grade && (people || run.target.id === "physics-inventory-v2") && status !== "invalid") {
    return <section className={"eval-verdict test-case-data eval-verdict-" + grade.status} aria-label="评测结论">
      <p className="eval-verdict-label">验证器诊断 · {people ? run.name : "出片前道具守恒"}</p>
      <h2>{grade.status.toUpperCase()} · {grade.score == null ? EVAL_STATUS[grade.status] : grade.score + " / 100"}</h2>
      {grade.dimensions.length > 0 && <table aria-label="验证器逐项得分">
        <thead><tr><th>维度</th><th>分数</th><th>证据</th></tr></thead>
        <tbody>{grade.dimensions.map(d => <tr key={d.id}><th scope="row">{d.name}</th>
          <td>{d.points ?? "待定"} / {d.max}</td><td>{d.evidence}</td></tr>)}</tbody>
      </table>}
      {people && grade.samples && (["before","after"] as const).map(side => {
        const sample = grade.samples![side];
        return <section key={side}>
          <h3>{side === "before" ? "负例" : "正例"} · {sample.accepted == null ? "待定" : sample.accepted ? "放行" : "拦截"}</h3>
          {sample.frames?.map((f, i) => <p key={i}><b>第 {i+1} 格 · {imageKinds[f.image_kind]} · 真人 {f.real_people ?? "未知"} · 白模 {f.mannequins ?? "未知"}</b>　{f.evidence}</p>)}
        </section>;
      })}
      <p>只评这组样本的数量检出与误报。通用判定为 {status.toUpperCase()}。</p>
    </section>;
  }
  const fixture = INDEPENDENT_CASES.find(item => item.slug === run.dataset.id);
  if (status === "inconclusive" && fixture && single && run.target.provider === "local-contract-probe" &&
      single.judgements?.length === 1 && single.judgements[0].grader_id === "fixture-pair-exact" &&
      single.trace === run.target.parameters.sha256 && /^[a-f0-9]{64}$/.test(single.trace)) {
    const ok = single.judgements[0].status === "pass" && single.output === '{"after": true, "before": false}';
    return <section className={"eval-verdict eval-verdict-" + (ok ? "pass" : "fail")} aria-label="评测结论">
      <p className="eval-verdict-label">独立快照 · 程序回归</p>
      <h2>{ok ? "PASS · 拒绝负例，接受正例" : "FAIL · 对照结果不符"}</h2>
      <h3>{fixture.label}</h3><p>{run.dataset.cases[0]?.input}</p>
      <p>只核对本例程序输出。通用观察结论仍为无法判定，不评价整片观感。</p>
    </section>;
  }
  return <section className={`eval-verdict eval-verdict-${status}`} aria-label="评测结论">
    <p className="eval-verdict-label">整轮自动判定 · {tasks[name ?? ""] ?? "执行核对"}</p>
    <h2>{status.toUpperCase()} · {EVAL_STATUS[status]}</h2>
    <h3 className="eval-run-name">{run.name}</h3>
    {!consistent ? <p>判定与执行清单不匹配，停止展示结论。</p> : <>
      <p className="eval-verdict-counts">计划 {report.planned} 项 · 追加 {report.total - report.planned} 项 · 已有输出 {report.submitted}/{report.total} · 可判定 {report.decided}/{report.total}</p>
      {report.pass_rate != null && <p>仅已判定项通过率 {(report.pass_rate * 100).toFixed(1)}%{report.first_pass_rate != null && ` · 各案例首次通过率 ${(report.first_pass_rate * 100).toFixed(1)}%`}</p>}
      {rows.map(row => {
        const record = data.evidence_records.find(e => e.id === row.evidence_id && e.trial_id === row.trial_id && e.run_id === run.id);
        const metric = record?.measurements.find(m => m.id === row.measurement_id);
        return <div className="eval-trial-line" key={row.trial_id}>
          <strong>{row.trial_id} · {EVAL_STATUS[row.status]}</strong>
          <p className="eval-summary-text">{row.reason}</p>
          {metric && metric.value !== null && <p className="eval-key-measurement">复核数值 · {metric.unit === "fraction" ? `照片矩形占比 ${(metric.value * 100).toFixed(2)}%` : `报告标记 ${metric.value} ${metric.unit}`}</p>}
        </div>;
      })}
    </>}
    <p className="eval-verdict-context">仅对声明的命题判定。历史评分和评审意见单列，无法判定不放行。</p>
  </section>;
}
