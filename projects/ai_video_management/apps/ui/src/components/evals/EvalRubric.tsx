import { MeasurementReport } from "./EvalMeasurement";
import { useState } from "react";
import { EVAL_STATUS, type EvalRunDetails, type EvalRunSummary } from "../../lib/evalSuite";

type Score = number | "na" | "unknown";
export type Definition = {
  version: string; partial_min: number; pass_min: number;
  dimensions: { id: string; name: string; weight: number; critical: boolean; applicable: boolean; anchors: string[] }[];
};
type Assessment = {
  id: string; created_at: string; definition: Definition;
  review: { trial_id: string; reviewer: string; ratings: { id: string; score: Score; quote: string; reason: string }[] };
  result: { score: number | null; status: string; critical_gate: string; failed: string[]; unknown: string[] };
};
type Comparison = { comparable: false; reason: string } | { comparable: true; before: number; after: number; dimensions: Record<string, Score> };
export type RubricRecords = { records: Assessment[]; status?: string; reason?: string; comparison?: Comparison };

export function RubricPolicy({ rule, compact }: { rule: Definition; compact?: boolean }): JSX.Element {
  return <>
    {!compact && <>
    <h2>多维评分 · v{rule.version}</h2>
    <p>每项按 0、1、2 分评分，得分除以 2 后按权重相加。仅案例预先声明的不适用项可排除，其余权重按比例折算。缺少判断依据时不计总分。</p>
    <p>达到 {rule.pass_min} 分且关键项全部满分才通过。低于 {rule.partial_min} 分为未通过，其余为部分命中。多维评分不改变自动判定。</p></>}
    <div className="eval-data-scroll"><table className="rubric-grid"><thead><tr>
      <th>维度</th><th>权重</th><th>0 分</th><th>1 分</th><th>2 分</th>
    </tr></thead><tbody>{rule.dimensions.map(d => <tr key={d.id}>
      <th>{d.name}{d.critical && <small>关键项</small>}</th><td>{d.applicable ? d.weight + "%" : "不适用"}</td>
      {d.anchors.map((text, index) => <td key={index}>{text}</td>)}
    </tr>)}</tbody></table></div>
  </>;
}

const numberText = (n: number) => Number(n.toFixed(2)).toString();
const label = (score: Score) => typeof score === "number" ? score + "/2" : score === "na" ? "不适用" : "未知";

function Scores({ item, comparison }: { item: Assessment; comparison?: Comparison }): JSX.Element {
  const { result, definition, review } = item;
  const blocked = definition.dimensions.filter(d => result.failed.includes(d.id)).map(d => d.name);
  const baseline = comparison?.comparable ? comparison : null;
  return <>
    <p className="test-case-note">{review.trial_id} · {review.reviewer} · 规则 v{definition.version} · {new Date(item.created_at).toLocaleString("zh-CN")}</p>
    <div className="rubric-summary">
      <strong>{result.score === null ? "暂无总分" : numberText(result.score) + " / 100"} · {result.status === "partial" ? "部分命中" : EVAL_STATUS[result.status]}</strong>
      <span>关键项闸门 · {EVAL_STATUS[result.critical_gate]}</span>
    </div>
    {blocked.length > 0 && <p>关键项未达标 · {blocked.join("、")}</p>}
    {baseline && <p>基线 {numberText(baseline.before)} 分 → 本次 {numberText(baseline.after)} 分</p>}
    {comparison && !comparison.comparable && <p role="status">{comparison.reason}</p>}
    <div className="eval-data-scroll"><table className="rubric-grid"><thead><tr>
      <th>维度</th><th>权重</th>{baseline && <th>基线</th>}<th>本次</th><th>依据与原文</th>
    </tr></thead><tbody>{definition.dimensions.map(d => {
      const row = review.ratings.find(r => r.id === d.id)!;
      return <tr key={d.id}>
        <th>{d.name}{d.critical && <small>关键项</small>}</th><td>{d.applicable ? d.weight + "%" : "不适用"}</td>
        {baseline && <td>{label(baseline.dimensions[d.id])}</td>}
        <td>{label(row.score)}{typeof row.score === "number" && <progress max="2" value={row.score} aria-label={d.name} />}</td>
        <td>{row.reason}{row.quote && <blockquote>{row.quote}</blockquote>}</td>
      </tr>;
    })}</tbody></table></div>
    <details><summary>查看本次冻结评分标准</summary><RubricPolicy rule={definition} /></details>
  </>;
}

function Compare({ data }: { data: EvalRunDetails }): JSX.Element {
  const [runs, setRuns] = useState<EvalRunSummary[]>();
  const [error, setError] = useState("");
  async function load() {
    try {
      const response = await fetch("/api/evals", { cache: "no-store" });
      if (!response.ok) throw new Error();
      const list = (await response.json()).runs as (EvalRunSummary & { fingerprint: string })[];
      setRuns(list.filter(r => r.id !== data.run.id && r.fingerprint === data.run.fingerprint));
    } catch { setError("无法获取基线列表"); }
  }
  if (error) return <p role="alert">{error}</p>;
  if (!runs) return <button type="button" onClick={load}>选择对比版本</button>;
  return runs.length ? <label>选择基线运行 <select defaultValue="" onChange={event => {
    if (event.target.value) window.location.assign("/evals/report?" + new URLSearchParams({run: data.run.id, baseline: event.target.value}));
  }}><option value="">请选择</option>{runs.map(r => <option key={r.id} value={r.id}>{r.name} · {new Date(r.created_at).toLocaleString("zh-CN")}</option>)}</select></label> : <p>暂无同一案例与规则的其他运行。</p>;
}

export function EvalRubric({ data }: { data: EvalRunDetails }): JSX.Element | null {
  return <>
    {data.measurement_error && <p role="alert">测量记录无法复核，暂停评估。</p>}
    <MeasurementReport records={data.measurements} />
    <HistoricalScores data={data} />
  </>;
}

function HistoricalScores({data}: {data: EvalRunDetails}) {
  const rubric = data.rubric;
  if (rubric?.status === "invalid") return <p role="alert">多维评分失效 · {rubric.reason}</p>;
  if (!rubric?.records.length) return null;
  const latest = new Map(rubric.records.map(r => [r.review.trial_id, r]));
  const history = rubric.records.filter(r => latest.get(r.review.trial_id) !== r);
  return <section className="test-case-data rubric-section" aria-label="多维评分">
    <h2>{data.measurements?.length ? "历史人工评分 · 原规则" : "多维评分 · 原文重评"}</h2>
    {data.run.dataset.id === "st2_v1" && <p role="note"><strong>旧题定位有误。</strong>本次评分针对腰封侧的左臂，不能用于判断贴床侧右臂缺失感是否检出。</p>}
    {data.run.dataset.id === "st5_v1" && <p role="note">此案例已删除，仅保留历史评分与证据。</p>}
    <p>评审人逐项给分，程序核对引文并计算结果。未重新执行被测流程，不替代整轮自动判定。</p>
    {Array.from(latest.values()).map(item => <Scores key={item.id} item={item} comparison={rubric.comparison} />)}
    {history.length > 0 && <details><summary>此前重评记录（{history.length}）</summary>{history.map(item => <Scores key={item.id} item={item} />)}</details>}
    {data.run.trials.length === 1 && <Compare data={data} />}
  </section>;
}
