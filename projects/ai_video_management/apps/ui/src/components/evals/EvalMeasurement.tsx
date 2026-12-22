import { CaseRefs } from "./EvalCaseFlow";
import profiles from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/measurements.json" with { type: "json" };
import samples from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/measurement_examples.json" with { type: "json" };
import scoring from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/scoring.json" with { type: "json" };
import rules from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/assessment.json" with { type: "json" };
import { EVAL_TEST_CASES, type PublicCase } from "../../lib/evalSuite";

const categories = {
  structural: "结构", semantic: "语义", relational: "关系", grounding: "证据支持",
  coverage: "覆盖范围", procedural: "执行过程", pragmatic: "表达行为",
};
type Category = keyof typeof categories;
type Field = {id: string; question: string; values: string[]};
type Profile = {task: string; categories: Record<Category, Field[]>};
const entries = Object.entries(categories) as [Category, string][];

type Example = string | number | boolean | never[];
type ExampleTable = Record<string, Example[]>;
type RuleMap = Record<string, {full: string; partial: string; zero?: string; alternative?: string}>;

function formatValue(value: Example, field: string) {
  if (Array.isArray(value)) return "未提及";
  if (typeof value === "boolean") {
    if (field === "duration") return value ? "存在" : "缺失";
    return value ? "放行" : "拦截";
  }
  const names: Record<string, string> = {
    environment: "空景", realistic: "写实人物图", storyboard: "人物故事板",
    dict: "对象", list: "数组", NoneType: "null", absent: "缺失", invalid_json: "无法解析",
  };
  return names[value] ?? String(value);
}

function dimensionIds(method: string, id: string, mapping?: RuleMap) {
  if (mapping) return Object.entries(mapping)
    .filter(([, rule]) => Object.values(rule).some(expr => expr.split(" ").some(t => t.startsWith(id + ":"))))
    .map(([key]) => key);
  if (method === "attempts") return [id.startsWith("before") ? "rejection" : "acceptance", "repeat"];
  if (method === "json") return id === "type" ? ["shape"] : id === "shots" ? ["shots", "fields"] : ["fields"];
  return [id.slice(id.indexOf("_") + 1), "detection"];
}

export function MeasurementStage({row}: {row: PublicCase}) {
  const profile = profiles[row.defect as keyof typeof profiles];
  const empty = entries.filter(([key]) => !profile.categories[key].length).map(([, label]) => label);
  return <section className="case-measurement" aria-label="阶段一 · 测量">
    <div className="stage-heading">
      <h2>阶段一 · 测量 <small>{Object.values(profile.categories).flat().length} 项</small></h2>
      <CaseRefs at="measure" /><a href="#case-assessment">转到阶段二 · 评估 ↓</a>
    </div>
    <p>{profile.method === "inventory" ? "样本甲为错误图，样本乙为正确图。每组 1 张，先识别图片类型，再数真人和白模" : profile.task.replace(/。$/, "")}。最后一列的 PASS 和 FAIL 是整组测量的示例，不代表本次运行结果。</p>
    <MeasurementTable row={row} />
    {empty.length > 0 && <small>本例不采集（0 项）　{empty.join("、")}</small>}
  </section>;
}

function MeasurementTable({row, observations}: {row: PublicCase; observations?: Record<Category, Observation[]>}) {
  const profile = profiles[row.defect as keyof typeof profiles];
  const recorded = new Map(observations ? Object.values(observations).flat().map(o => [o.predicate, o]) : []);
  const examples: ExampleTable = samples[row.defect as keyof typeof samples];
  const mapping = rules[row.defect as keyof typeof rules];
  const {dimensions} = scoring[row.scoring as keyof typeof scoring];
  const fields = entries.flatMap(([key, name]) =>
    (profile.categories[key] as Field[]).filter(f => !observations || recorded.has(f.id)).map(f => ({...f, name})));
  return (
    <div className="eval-data-scroll">
      <table className="measurement-grid" aria-label="测量项与结果示例">
        <thead><tr><th>类别</th><th>测量项</th><th>{observations ? "本次测量" : "用于判断"}</th><th>结果示例</th></tr></thead>
        <tbody>{fields.map(f => {
          const actual = recorded.get(f.id);
          const ids = dimensionIds(profile.method, f.id, mapping);
          const related = dimensions.filter(d => ids.includes(d.id)).map(d => d.name);
          return <tr key={f.id}>
            <td>{f.name}</td>
            <th scope="row">{f.question}</th>
            <td>{actual ? <>
              <strong>{actual.coverage === "absent" ? "未提及" : actual.coverage === "unknown" ? "无法确定" : String(actual.value)}</strong>
              {actual.evidence[0]?.text_span && <details><summary>原文</summary><q>{actual.evidence[0].text_span}</q></details>}
            </> : f.id.endsWith("_evidence") ? "核对计数依据" : related.join("、")}</td>
            <td>{examples[f.id].map((value, i) =>
              <div key={i} className="measurement-sample">
                <b className={i ? "sample-pass" : "sample-fail"}>{i ? "PASS" : "FAIL"}</b>
                <span>{formatValue(value, f.id)}</span>
              </div>)}</td>
          </tr>;
        })}</tbody>
      </table>
    </div>
  );
}

export function RuleInputs({row, dimension}: {row: PublicCase; dimension: string}) {
  const ruleMap: RuleMap | undefined =
    rules[row.defect as keyof typeof rules];
  if (!ruleMap) return null;
  const {full, partial, alternative, zero} = ruleMap[dimension];
  const profile: Profile = profiles[row.defect as keyof typeof profiles];
  const questions = new Map(Object.values(profile.categories).flat().map(f => [f.id, f.question]));
  const format = (expr: string) => expr.split(" ").map(term => {
    const [id, value] = term.split(":");
    return <li key={term}>{questions.get(id)} · {value === "*" ? "已提及" : value.replaceAll("|", "或")}</li>;
  });
  return <details className="measure-links"><summary>计分条件</summary>
    {zero && <>以下条件同时成立为零分<ul>{format(zero)}</ul></>}
    满分需全部满足<ul>{format(full)}</ul>
    {alternative && <>或同时满足以下条件<ul>{format(alternative)}</ul></>}
    未满分时，满足任一项得半分<ul>{format(partial)}</ul>
    其余为零分。相关观察无法确定时暂不计分。
  </details>;
}

type Observation = {
  observation_id: string; predicate: string; value: string | number | boolean | null; coverage: string;
  evidence: {text_span?: string; pointer?: string}[]; verification_status: string;
};
export type MeasurementReplay = {
  historical?: boolean; id: string; measurement: {task_id: string; context: {observer: string; requirements: Profile["categories"]};
    observations: Record<Category, Observation[]>};
  assessment: {score: number | null; status: string; policy_digest: string;
    dimensions: {name: string; max: number; points: number | null; critical: boolean}[]};
};

export function MeasurementReport({records}: {records?: MeasurementReplay[]}) {
  return <>{records?.map(({id, historical, measurement: m, assessment: result}) =>
    <section key={id} className="case-score" aria-label="原子测量与评估">
      <h2>{m.task_id} · 阶段一 · 测量</h2>
      <p>{m.context.observer} · 只核对这次运行的原文。引文可定位，画面事实未重新验证。</p>
      {EVAL_TEST_CASES.filter(row => row.id === m.task_id).map(row =>
        <MeasurementTable key={row.id} row={row} observations={m.observations} />)}
      <h2>阶段二 · 评估</h2>
      <p><strong>{result.status.toUpperCase()} · {result.score == null ? "证据不足" : result.score + " / 100"}</strong>　{historical ? "旧版仅评图 B，未测试当前正例。" : "按当前规则复算，历史评分单独保留。"}</p>
      <ul>{result.dimensions.map(d => <li key={d.name}>{d.name}　{d.points ?? "待定"} / {d.max}
        {d.critical && d.points !== null && d.points < d.max && " · 关键项未满分"}</li>)}</ul>
      <small>测量记录 {id.slice(0, 12)} · 评分策略 {result.policy_digest.slice(0, 12)}</small>
    </section>)}</>;
}
