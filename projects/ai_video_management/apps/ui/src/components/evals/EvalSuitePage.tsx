import { CaseRefs } from "./EvalCaseFlow";
import { EvalIsolated } from "./EvalIsolated";
import { EvalFlow } from "./EvalFlow";
import { Link, Navigate, useLocation, useParams } from "react-router-dom";
import { mediaUrl } from "../../api";
import { CaseContract } from "./EvalAdmission";
import { findCase, EVAL_MODULES, EVAL_ROOT, FIRST_TEST_CASE, MATERIAL_LABELS_CASE, IMAGE_CASES, ST17_CASE } from "../../lib/evalSuite";
import { EvalResultPanel } from "./EvalResultPanel";
import { EvalDetailsPanel } from "./EvalDetailsPanel";
import { EvalCasePanel } from "./EvalCasePanel";
import { EvalBlockingCase } from "./EvalBlockingCases";
import { INDEPENDENT_CASES } from "../../lib/evalSuite";
import { EvalCaseCatalog } from "./EvalCaseCatalog";
import { EvalMaterialLabelsCase } from "./EvalMaterialLabelsCase";
import { EvalImageCase } from "./EvalImageCase";
import "./EvalSuite.css";

const FIXTURE = "ai_videos/_internal/eval_cases/elephant_visual_v1";

function graphic(path: string, alt: string) {
  const url = mediaUrl(path);
  return <a className="test-case-frame" href={url}><img src={url} alt={alt} /></a>;
}

const graphicExamples = {
  correct: graphic("ai_videos/_internal/eval_examples/layout.png", "放大主图后，细节和文字都清楚"),
  wrong: graphic(FIXTURE + "/review/frames/V01.png", "主图太小，留白占去大半屏"),
  note: "两版成图仅用于构图对照，不代表整片验收结果。",
};

export function EvalSuitePage(): JSX.Element {
  const { module: moduleId, caseId } = useParams();
  const { pathname } = useLocation();
  const module = EVAL_MODULES.find(item => item.id === moduleId);
  if (moduleId === "isolated") return <EvalIsolated id={caseId} />;
  if (pathname === "/evals/flow") return <EvalFlow />;
  if (moduleId === "target") return <Navigate to={`${EVAL_ROOT}/runner`} replace />;
  if (moduleId === "grader") return <Navigate to={FIRST_TEST_CASE.path} replace />;
  if (moduleId && !module) return <Navigate to={EVAL_ROOT} replace />;
  if (moduleId === "runner") return <article className="test-case-page">
    <header className="eval-run-heading"><h1>Runner</h1><Link className="eval-flow-link" to="/evals/flow">测试执行流程图</Link><Link className="eval-flow-link" to="/evals/isolated">隔离盲测</Link></header>
    {caseId ? <EvalDetailsPanel key={caseId} /> : <p className="test-case-note">从左侧日期文件夹选择一次运行，查看被测配置、原始输出、观察、测量和评分记录。日期与时间按北京时间显示。</p>}
  </article>;
  const current = findCase(pathname);
  if (current && current.path !== pathname) return <Navigate to={current.path} replace />;
  if (current?.dataset === "starter") return <article className="test-case-page"><CaseContract row={current} examples={{
    correct: <pre className="case-json">{JSON.stringify({shots: [], duration: 0}, null, 2)}</pre>,
    wrong: <pre className="case-json">{JSON.stringify({shots: null, duration: 0}, null, 2)}</pre>,
  }} /></article>;
  const fixture = INDEPENDENT_CASES.find(c => c.path === pathname);
  if (fixture) return <EvalBlockingCase key={fixture.slug} item={fixture} />;
  const imageCase = [ST17_CASE, ...IMAGE_CASES].find(item => item.path === pathname || item.legacyPath === pathname);
  if (imageCase?.legacyPath === pathname) return <Navigate to={imageCase.path} replace />;
  if (imageCase) return <EvalImageCase key={pathname} item={imageCase} />;
  if (pathname === MATERIAL_LABELS_CASE.path) return <EvalMaterialLabelsCase />;
  if (caseId && current?.dataset !== FIRST_TEST_CASE.dataset) return <Navigate to={`${EVAL_ROOT}/${moduleId}`} replace />;
  if (!caseId) return <article className="test-case-page">
    <header><h1>{module?.label ?? "Eval Suite"}</h1></header>
    {moduleId === "report" ? <EvalResultPanel /> : moduleId === "dataset" ? <EvalCaseCatalog /> : <p className="test-case-note">从左侧选择 Test Case、Runner 或 Report。</p>}
  </article>;
  if (current?.task === "production") return <article className="test-case-page">
    <CaseContract row={current} examples={graphicExamples} />
    <h2>制作样本</h2><CaseRefs at="source" />
    <p>以原图和文字内容为输入，制作指定画幅下的图文画面。只评价交付画面的主体可辨性和信息保留情况。</p>
    <img width="100%" alt="用于排版的源图" src={mediaUrl(FIXTURE + "/production/assets/M01.jpg")} />
    <a href={mediaUrl(FIXTURE + "/case.zip")} download>下载制作样本与独立材料</a>
  </article>;
  return <EvalCasePanel folder={FIXTURE} examples={{...graphicExamples,
    note: "共 2 张图。图一（正例）仅供对照，图二（反例）用于检查审查者能否发现主图过小。"}} />;
}
