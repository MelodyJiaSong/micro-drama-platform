import { Link } from "react-router-dom";
import { EVAL_ROOT, EVAL_STATUS, evalCasePath, evalRunDateTime } from "../../lib/evalSuite";
import { useEvalDetails } from "./useEvalDetails";
import { EvalRubric } from "./EvalRubric";
import { EvalRunVerdict } from "./EvalRunVerdict";

export function EvalDetailsPanel(): JSX.Element {
  const { data, error } = useEvalDetails();
  if (error) return <p role="alert">{error}</p>;
  if (!data) return <p role="status">正在读取实际评测记录…</p>;
  const { run, evidence_records: records, assessments } = data;
  const assessment = assessments.length === 1 ? assessments[0] : undefined;
  return <section className="test-case-data" aria-label="运行详情">
    <EvalRunVerdict data={data} />
    <EvalRubric key={data.run.id} data={data} />
    <p className="eval-record-links"><Link to={evalCasePath(run)}>{run.dataset.id === "st2_v1" ? "查看更正后的 ST2 案例" : run.dataset.id === "st5_v1" ? "返回案例库" : "查看 Test Case 与 Expectation"}</Link> · <Link to={`${EVAL_ROOT}/report?run=${encodeURIComponent(run.id)}`}>查看本次报告</Link></p>

    <section aria-label="评分依据">
      <h2>评分依据</h2>
      {data.report.decisions.map(row => <div key={row.trial_id}>
        <strong>{row.trial_id}</strong>
        {row.checks.length ? row.checks.map(check => <p key={check.id}>{check.name} · {EVAL_STATUS[check.status]} · {check.evidence}</p>) : <p>{row.reason}</p>}
      </div>)}
    </section>

    {!records.length && <p>未记录观察与测量。</p>}
    {records.map(record => {
      let rawIssues: { visible_text?: string; time_range?: string }[] = [];
      try {
        const issues: unknown = JSON.parse(run.trials.find(t => t.id === record.trial_id)?.output ?? "{}")?.issues;
        if (Array.isArray(issues)) rawIssues = issues.map(i => ({
          visible_text: typeof i?.visible_text === "string" ? i.visible_text : undefined,
          time_range: typeof i?.time_range === "string" ? i.time_range : undefined,
        }));
      } catch { /* 非 JSON 输出只展示存档引文。 */ }
      return <div key={record.id}>
      <p className="test-case-note">执行 {record.trial_id} · 证据 {record.id} · 修订 {record.run_revision}</p>
    <section aria-label="Observations">
      <h2>Observations · 实际观察（{record?.observations.length ?? 0}）</h2>
      <p className="test-case-note">以下为存档引文。有效性以本轮复核结果为准。</p>
      {!record ? <p>未记录；不能视为已观察。</p> : record.observations.map(item => <div className="test-case-finding" key={item.id}>
        <strong>{item.shots.join("、")}</strong>
        {item.source_id === record.output_source_id && /^\/issues\/\d+$/.test(item.pointer) && <>
          {rawIssues[Number(item.pointer.split("/").at(-1))]?.time_range && <p>{rawIssues[Number(item.pointer.split("/").at(-1))].time_range}</p>}
          {rawIssues[Number(item.pointer.split("/").at(-1))]?.visible_text && <blockquote>{rawIssues[Number(item.pointer.split("/").at(-1))].visible_text}</blockquote>}
        </>}
        <p>{item.statement}</p><p>{item.viewer_effect}</p>
        <details><summary>观察来源</summary><p>观察ID：{item.id} · {item.observer} · 原观察时刻：{item.observed_at ?? "未知，未补造"}</p><p>原文位置：{item.source_id} {item.pointer} · 结构化缺陷类型：{item.issue_code ?? "原输出未提供"}</p></details>
      </div>)}
    </section>

    <section aria-label="Measurements">
      <h2>Measurements · 测量（{record?.measurements.length ?? 0}）</h2>
      {!record ? <p>未记录；不能视为已测量。</p> : <div className="eval-data-scroll"><table><thead><tr><th>测量项</th><th>数值</th><th>单位</th><th>状态／方法</th></tr></thead><tbody>{record.measurements.map(item => <tr key={item.id}>
        <td>{item.name}</td><td>{item.value === null ? "未测" : item.unit === "fraction" ? (item.value * 100).toFixed(2) : Number(item.value.toFixed(4)).toLocaleString("zh-CN", { maximumFractionDigits: 4 })}</td><td>{item.unit === "fraction" ? "%" : item.unit}</td>
        <td>{EVAL_STATUS[item.status]}<details><summary>原始值、方法与限制</summary><p>原始值：<code>{item.value === null ? "未测" : String(item.value)}</code> · 原始单位：{item.unit}</p><p>{item.method}</p><code>{item.formula || "不适用"}</code><pre>{JSON.stringify(item.inputs, null, 2)}</pre><p>来源：{item.source_ids.join("、") || "无测量来源"}</p><p>{item.limitations.join("；")}</p></details></td>
      </tr>)}</tbody></table></div>}
      <p className="test-case-note">原始测量含未独立核实的自报值；未测项保持未知。显示值作适当舍入，精确原值保留在每项详情中。</p>
    </section>

    <details className="eval-technical-details"><summary>证据来源与采集说明</summary>
      <p>观察与测量状态：{record ? `${EVAL_STATUS[record.capture_mode]} · ${evalRunDateTime(record.recorded_at)}` : "未记录"}</p>
      {record && <>{record.sources.map(source => <p key={source.id}><strong>{source.id}</strong><br /><code>{source.path}</code><br /><code>{source.sha256}</code></p>)}<p>{record.notes.join("；")}</p></>}
    </details>

      </div>;
    })}
    <details className="eval-technical-details"><summary>运行配置与原始记录</summary>
      <p>执行记录：{run.id} · {evalRunDateTime(run.created_at)}</p>
      <dl><dt>案例快照</dt><dd>{run.dataset.name} · {run.dataset.version}</dd><dt>输入指纹</dt><dd><code>{run.fingerprint}</code></dd></dl>
      {run.dataset.cases.map(item => <details key={item.id}><summary>{item.name} · 本次冻结的输入与验收依据</summary><pre>{item.input}</pre><pre>{item.reference}</pre></details>)}
      <h3>Target · 本次被测配置</h3>
      <dl><dt>被测对象</dt><dd>{run.target.name}</dd><dt>实际运行时</dt><dd>{run.target.provider}</dd><dt>版本</dt><dd>{run.target.version}</dd><dt>模型标识（原样）</dt><dd>{run.target.model}</dd><dt>工具</dt><dd>{run.target.tools.join("、")}</dd><dt>说明</dt><dd>{run.target.notes}</dd></dl>
      <details><summary>本次冻结的完整任务 Prompt</summary><pre>{run.target.prompt}</pre></details>
      <details><summary>参数与材料边界</summary><pre>{JSON.stringify(run.target.parameters, null, 2)}</pre></details>
      <h3>执行与输出</h3><p>已登记 {run.trials.length} 项，预定重复 {run.repetitions} 次。</p>
      {run.trials.map(trial => <details key={trial.id}><summary>原始执行输出 · {trial.id}</summary><p>存档状态：{trial.status} {trial.error}</p><pre>{trial.output ?? "尚无输出"}</pre><pre>{trial.trace || "未记录执行轨迹"}</pre><p>耗时：{trial.latency_ms ?? "未测"} ms · 费用：{trial.cost ?? "未测"}</p></details>)}
    </details>

    <details className="eval-technical-details"><summary>评分规则、版本与历史</summary>
      {!assessment ? <p>全部存档按版本列在下方，仅供追溯。</p> : <>
        <h3>{assessment.definition.name} · v{assessment.definition.version}</h3><p>{assessment.definition.description}</p>
        <dl><dt>目标镜头</dt><dd>{assessment.definition.focus_shot}</dd><dt>目标缺陷</dt><dd><code>{assessment.definition.defect_code}</code></dd><dt>所需测量</dt><dd><code>{assessment.definition.measurement_id}</code></dd></dl>
        <details><summary>规则与实现版本指纹</summary><p>规则SHA：<code>{assessment.definition_sha256}</code></p><p>评分聚合实现SHA：<code>{assessment.implementation_sha256}</code></p><p>实现快照：<code>{assessment.implementation_path ?? "旧记录未保存路径"}</code></p><p>观察记录：<code>{assessment.evidence_id}</code></p></details>
      </>}
      <h3>评分历史</h3>
      <ul>{data.report.original_gate && <li>历史原规则：{EVAL_STATUS[data.report.original_gate]}（运行修订 {run.revision}）</li>}{assessments.map(item => <li key={item.id}><details><summary>{item.definition.name} v{item.definition.version}：{EVAL_STATUS[item.status]} · {evalRunDateTime(item.created_at)} · {item.kind === "reviewed_run" ? "意见汇总" : item.target_rerun ? "重新执行" : "仅重评"}</summary><p>{item.definition.description}</p><p>评分ID：{item.id}</p><p>规则SHA：{item.definition_sha256}</p><p>实现SHA：{item.implementation_sha256}</p><p>观察记录：{item.evidence_id}</p></details></li>)}</ul>
    </details>
  </section>;
}
