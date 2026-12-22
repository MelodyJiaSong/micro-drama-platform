import { CaseRefs } from "./EvalCaseFlow";
import { CaseContract, CaseScale, type CaseExamples } from "./EvalAdmission";
import { useLocation } from "react-router-dom";
import { findCase } from "../../lib/evalSuite";
import { useEffect, useState } from "react";
import { fetchFile, mediaUrl } from "../../api";
import type { Definition } from "./EvalRubric";

type Kind = "pair" | "review" | "visual" | "acceptance";
interface Rule { name: string; standard: string; before?: string; after?: string }
interface Frame { file: string; image_kind: string; real_people: number; mannequins: number; colors: string[] }
type Guide = {
  id: string; title: string; task: string; inputs: string; focus: string;
  problem: string; expectations: string[]; decision: string; limits: string; literal?: string;
} & (
  | { kind: "pair"; rubric: Rule[]; negative: string; positive: string;
      inventory?: Record<"before" | "after", Frame[]>; images: { before: string; after: string }; imageRole: "evidence" | "context" | "comparison" }
  | { kind: "review"; rubric: Definition["dimensions"] }
  | { kind: "visual" | "acceptance"; rubric: Rule[] }
);

export function validImage(side: "before" | "after", path: string) {
  return path?.startsWith(side + "/") && /^(before|after)\/(review\/|pack\/((upload|extra)\/)?)?[a-z0-9_-]+\.(png|webp|jpg)$/i.test(path);
}

const modes = { pair: "程序回归", review: "原文测量", visual: "视觉审查", acceptance: "人工验收" };
const filled = (value: unknown) => typeof value === "string" && value.trim().length > 0;
export function useCaseGuide(folder: string, kind: Kind) {
  const [guide, setGuide] = useState<Guide>();
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    void fetchFile(folder + "/guide.json").then(file => {
      const data: Guide = JSON.parse(file.content);
      if (data.id !== folder.split("/").at(-1) || data.kind !== kind ||
          ![data.title, data.task, data.inputs, data.focus, data.problem, data.decision, data.limits].every(filled) ||
          !data.expectations?.length || !data.expectations.every(filled) || !data.rubric?.length ||
          !data.rubric.every(r => filled(r.name)) ||
          (data.kind === "review" ? !data.rubric.every(r => r.anchors?.length === 3 && r.anchors.every(filled))
            : !data.rubric.every(r => filled(r.standard))) ||
          (data.kind === "pair" && (![data.negative, data.positive].every(filled) ||
            (data.inventory && !(["before","after"] as const).every(side =>
              data.inventory?.[side]?.length && data.inventory[side].every(f => validImage(side, f.file)))) ||
            !validImage("before", data.images?.before) || !validImage("after", data.images?.after) ||
            !["evidence","context","comparison"].includes(data.imageRole) ||
            !data.rubric.every(r => filled(r.before) && filled(r.after))))) {
        throw Error("本例的说明或评分标准不完整，无法核对。");
      }
      // 旧包按错误在左、正确在右描述图位。页面按样本身份说明，保留原包不变。
      if (data.id === "elephant_visual_v1" && data.kind === "visual") {
        data.task = "检查审查者能否指出照片被挤小，以及哪些细节在手机上看不清。";
        data.inputs = "同一张照片的两种竖屏排版。图一是正例，图二是反例。";
        data.decision = "按图二的审查原文逐项评分。图一只用于对照，本例不测正例误报。";
        data.limits = "25.06% 是问题画面中照片的面积占比，不是合格线。程序只核对像素、画幅、面积与输出标记。正确示例用于说明排版，不代表整片通过。";
        data.rubric.forEach(rule => { rule.standard = rule.standard.replace("左图", "错误示例"); });
      }
      if (data.id === "no_material_labels_v1") {
        data.limits = "评审人判断文字含义与页面性质，程序只核对报告计数。两张示例都取自视频原帧。";
      }
      if (data.id === "gesture-aim") {
        data.literal = data.literal?.replace("左图为", "错误示例为").replace("右图为", "正确示例为");
      }
      if (active) setGuide(data);
    }).catch(err => { if (active) setError(String(err)); });
    return () => { active = false; };
  }, [folder, kind]);
  return { guide, guideError: error };
}

export function CaseIntro({ guide, examples }: { guide: Guide; examples: CaseExamples }) {
  const row = findCase(useLocation().pathname);
  if (!row || guide.id !== row.dataset) return <p role="alert">样本与用例不匹配。</p>;
  return <>
    <CaseContract row={row} sampleProblem={guide.problem} examples={examples} />
    <details className="case-context">
      <summary>样本背景与输入 · {"inventory" in guide ? "人物盲审" : modes[guide.kind]}</summary>
      <dl>{guide.task !== row.label && <><dt>样本任务</dt><dd>{guide.task}</dd></>}
        <dt>已知输入</dt><dd>{guide.inputs}</dd></dl>
      {guide.kind !== "review" && <><h2>问题在哪里</h2><p>{guide.problem}</p></>}
    </details>
  </>;
}

export function CaseGuide({ guide, folder }: { guide: Guide; folder: string }) {
  const row = findCase(useLocation().pathname);
  if (!row || guide.id !== row.dataset) return <p role="alert">样本与用例不匹配。</p>;
  const pair = guide.kind === "pair";
  return <section className="test-case-data case-guide" aria-label="Test Case 定义">
    {guide.kind === "review" && <>
      <h2>Expectation · 期望行为</h2>
      <p>{guide.problem}</p>
      <ul>{guide.expectations.map(text => <li key={text}>{text}</li>)}</ul>
      <p><b>允许的情况</b>　{guide.limits}</p>
    </>}
    <CaseScale row={row} />
    {guide.kind !== "review" && <>
    <details className="case-context" open={!pair}>
    <summary>样本依据与边界</summary>
    <h2>Expectation · 期望行为</h2>
    {guide.kind === "visual" ? <p>按原尺寸和手机尺寸检查主图、说明和关键标记，指出看不清的位置和原因。</p>
      : <ol>{guide.expectations.map(text => <li key={text}>{text}</li>)}</ol>}
    <h2>Rubric · 评分标准</h2>
    <CaseRefs at="evidence" />
    {guide.id === "asset-origin" && <p>许可清单有三项。定妆照可参考人物外貌，站位图只表示相对位置，分镜只供审片。两组都没有上传审片分镜。</p>}
    <p className="case-decision">{pair && !("validator" in guide) ? "对照表只核对样本。验证器按上方分档计分。" : guide.decision}</p>
    <div className="eval-data-scroll">
      <table className={pair ? "case-pair-grid" : "case-rule-grid"} aria-label="逐项判定">
        <thead><tr><th scope="col">检查项</th><th scope="col">判定标准</th>
          {pair && <><th scope="col">负例证据</th><th scope="col">正例证据</th></>}
        </tr></thead>
        <tbody>{guide.rubric.map(row => <tr key={row.name}>
          <th scope="row">{row.name}</th><td>{row.standard}</td>
          {pair && <><td>{row.before}</td><td>{row.after}</td></>}
        </tr>)}</tbody>
      </table>
    </div>
    {guide.literal && <details><summary>核对样本原文与字段</summary><p>{guide.literal}</p></details>}
    <h2>判定边界</h2><p>{guide.limits}</p>
    </details>
    </>}
    <div className="case-files"><a href={mediaUrl(folder + "/case.zip")} download>{guide.kind === "visual" ? "下载历史素材包（含其他画面）" : "下载本例说明与独立材料"}</a>
      {pair && "validator" in guide && <p>以下脚本只复核样本，不给验证器打分。</p>}
      {pair && <p>解压后在本例目录运行 <code>python -I run.py</code>。依赖见 requirements.txt。预期输出为 before = false，after = true。</p>}
    </div>
  </section>;
}
