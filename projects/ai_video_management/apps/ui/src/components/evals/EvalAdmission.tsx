import { EvalCaseFlow, CaseRefs, caseDiagram } from "./EvalCaseFlow";
import { MeasurementStage, RuleInputs } from "./EvalMeasurement";
import { Link } from "react-router-dom";
import { ADMISSION_VERSION, SUBJECTS, EVAL_TEST_CASES, type PublicCase } from "../../lib/evalSuite";

import scoring from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/scoring.json" with { type: "json" };

import scopes from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/image_scopes.json" with { type: "json" };
import reviews from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/common_review.json" with { type: "json" };

const uses: Record<string, string> = {
  storyboard: "故事板", realistic: "写实人物图", clean_plate: "空景底图", vertical_graphic: "竖屏图文",
};
export const imageKinds: Record<string, string> = {
  storyboard: "人物故事板", realistic: "写实人物图", environment: "空景", mixed: "混合人物图",
  unknown: "无法确定", other: "其他",
};

export function AdmissionStandard() {
  return <section className="eval-standard" aria-label="准入标准">
    <strong>用例准入标准 · v{ADMISSION_VERSION}　{EVAL_TEST_CASES.length} 条用例</strong>
    <p><b>只收跨作品成立的判据。</b>换一个故事或换一种合理拍法，缺陷仍须成立。依赖剧情、揭晓顺序、镜头偏好或某一版剪辑的要求留在项目内。</p>
    <p>一个 ID 只测一个问题。先写清测试目的、实际输入和测试设置，再列出期望、正反例和判断边界。各例按实际评分对象区分验证流程、程序校准和制作结果。</p>
    <ol>
      <li><b>隔离</b>每次只交付一份匿名输入。禁止读取用例、同组样本和历史。无隔离证明的结果只作诊断。<a href="/eval-review/index.html#blind">查看隔离契约</a></li>
      <li><b>阶段一 · 测量</b>图片先核对用途。程序能查的先查，视觉事实由模型分步盲审。</li>
      <li><b>阶段二 · 评估</b>每项按证据取 0、1、2 档，分值事先固定。</li>
      <li><b>独立裁决</b>Python 只读分数与规则。总分达标且关键项满分才通过。缺证待定。</li>
    </ol>
  </section>;
}

const tasks: Record<string, string> = {
  detection: "审查检出", production: "制作结果", acceptance: "交付验收",
  observation: "规则核对", structure: "结构校验",
};

export type CaseExamples = { correct: React.ReactNode; wrong: React.ReactNode; note?: string };

function passRule(row: PublicCase) {
  const policy = scoring[row.scoring as keyof typeof scoring];
  if (policy.mode === "pair") {
    const scope = row.subject === "prompt" ? "本地脚本只核对本例约定的句式。"
      : row.subject === "image" ? "本地脚本只验证这组图片的判定规则。" : "本地复跑只验证本例规则。";
    return "正确版和错误版分别检查两轮。每轮都要拦截错误版、放行正确版，漏判或误报一次就不通过。" + scope;
  }
  const target = row.task === "production" ? "给竖屏成图评分" : policy.mode === "structure" ? "给方案结构评分"
    : policy.mode === "count" ? "给图片分类、计数和放行结果评分" : "给审查意见评分";
  return target + "。总分至少 " + policy.threshold + " 分，关键项全部满分。证据不足时不下结论。";
}

function CaseOpening({row, examples}: {row: PublicCase; examples: CaseExamples}) {
  const brief = row.brief;
  return <div className="case-opening">
    <section className="case-brief" aria-label="测试要点">
      <h2><span aria-hidden="true">01</span>测试目的</h2>
      <p className="case-purpose">{brief.purpose}</p>
      <dl className="case-focus">
        <dt>具体问题</dt><dd>{brief.question}</dd>
        <dt>测试输入</dt><dd>{brief.input}</dd>
        <dt>测试设置</dt><dd>{brief.setup}</dd>
        <dt>样本要求</dt><dd>{brief.expected}</dd>
        <dt>检查方法</dt><dd>{brief.observe}</dd>
        <dt>通过标准</dt><dd>{passRule(row)}</dd>
      </dl>
      <div className="cf-brief-links">
        <CaseRefs at="brief" />
        <span>测量项 <CaseRefs at="measure" repeat /></span>
        <span>评分依据 <CaseRefs at="answer" repeat /></span>
      </div>
    </section>
    <section className="case-examples" aria-label="正确与错误对照">
      <h2 aria-label="正确与错误对照"><span aria-hidden="true">02</span>正确与错误对照<CaseRefs at="examples" /></h2>
      <div className="test-case-comparison">
        {(["correct", "wrong"] as const).map(key => <section key={key} className={"example-" + key}>
          <h3><span aria-hidden="true">{key === "correct" ? "✓" : "×"}</span>{key === "correct" ? "正确" : "错误"}</h3>
          <CaseRefs at={key} /><p>{brief[key]}</p>
          {examples[key]}
        </section>)}
      </div>
      {examples.note && <p className="case-example-note">{examples.note}</p>}
    </section>
  </div>;
}

export function CaseContract({ row, sampleProblem, examples }: { row: PublicCase; sampleProblem?: string; examples: CaseExamples }) {
  const policy = scoring[row.scoring as keyof typeof scoring];
  const review = reviews[row.defect as keyof typeof reviews];
  const count = row.scoring === "count";
  const people = policy.mode === "count" && !count;
  return <header className="case-intro test-case-data">
    <div className="case-identity">
      <a href={row.path} aria-label={"用例永久链接 " + row.id}>{row.id}</a>
      <span>{SUBJECTS[row.subject]}</span>
      <Link to="#case-flow">本例流程图</Link>
      {row.category && <Link to={row.category.path}>{row.category.label}</Link>}
      {row.subject === "image" && <span>适用 · {uses[scopes[row.id as keyof typeof scopes]]}</span>}
      <span>{count ? "道具守恒审查" : people ? "人物盲审" : tasks[row.task]}</span>
    </div>
    <h1>{row.label}</h1>
    <CaseOpening row={row} examples={examples} />
    <EvalCaseFlow key={row.id} row={row} />
    <MeasurementStage row={row} />
    <details className="eval-admission">
      <summary>为什么适用于不同作品</summary>
      <dl><dt>通用判据</dt><dd>{review.invariant}</dd>
        <dt>适用示例</dt><dd>{review.contexts.join("、")}</dd>
        <dt>允许的变化</dt><dd>{review.allowed}</dd></dl>
    </details>
    {(row.dataset === "starter" || row.task === "production") && <CaseScale row={row} />}
    <details className="eval-admission">
      <summary>评分复核 · {tasks[row.task]} · v{row.version}</summary>
      <dl>{!people && row.criterion !== sampleProblem && <><dt>判据</dt><dd>{row.criterion}</dd></>}{!people && row.problem !== sampleProblem && <><dt>问题</dt><dd>{row.problem}</dd></>}<dt>正例</dt><dd>{row.positive}</dd>
        <dt>反例</dt><dd>{row.negative}</dd><dt>边界</dt><dd>{row.boundary}</dd></dl>
      {policy.mode === "pair" && <p>正负例各复跑两次。程序回归只证明脚本行为。</p>}
      {count && <p>盲审只列物品。Python 核对数量、坐标和拦截结果。样本校验不计入验证器得分。</p>}
    </details>
  </header>;
}

export function CaseScale({row}: {row: PublicCase}) {
  const policy = scoring[row.scoring as keyof typeof scoring];
  const count = row.scoring === "count";
  const people = policy.mode === "count" && !count;
  return <section id="case-assessment" className="case-score" aria-label="阶段二 · 评估">
    <h2>阶段二 · 评估</h2>
    <p className="case-rule"><b>评分依据</b><CaseRefs at="answer" />　{caseDiagram(row).answer.text}</p>
    {policy.mode === "review" && <h3>Rubric · 评分标准</h3>}
    {policy.mode === "review" && <p>给验证器的审查原文打分。Python 根据已记录的事实逐项选档、计分并核对关键项。</p>}
    <div className="cf-scale-title"><b>分档与权重</b><CaseRefs at="scale" /></div>
    <div className="eval-data-scroll">
      <table className="case-levels" aria-label="观察与分档">
        <thead><tr><th>维度</th><th>观察依据</th><th>0 档</th><th>1 档</th><th>2 档</th></tr></thead>
        <tbody>{policy.dimensions.map(d => <tr key={d.id}>
          <th scope="row">{d.name}{d.critical && <small>关键项</small>}</th>
          <td>{d.observe}<RuleInputs row={row} dimension={d.id} /></td>
          {d.anchors.map((text, i) => <td key={i}><b>{i * d.weight / 2} 分</b>{text}</td>)}
        </tr>)}</tbody>
      </table>
    </div>
    <p className="case-rule"><b>怎样通过</b><CaseRefs at="threshold" />　总分 ≥ {policy.threshold} 分，关键项全部满分。缺证时暂不判定。</p>
    {people && <p className="case-rule">按参考标注逐图计分。两组都按同一目标逐格判断，任何一格不符就拦截该组。</p>}
    {count && <p className="case-rule">Python 只放行 1 把。验证器须拦截 2 把、放行 1 把。</p>}
  </section>;
}
