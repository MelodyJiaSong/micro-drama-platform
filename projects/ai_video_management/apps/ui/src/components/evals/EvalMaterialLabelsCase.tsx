import { CaseGuide, CaseIntro, useCaseGuide } from "./EvalCaseGuide";
import { useEffect, useState } from "react";

import { fetchFile, mediaUrl } from "../../api";
import { EVAL_STATUS, MATERIAL_LABELS_CASE, type MaterialLabelsCaseDefinition } from "../../lib/evalSuite";

export function EvalMaterialLabelsCase(): JSX.Element {
  const folder = MATERIAL_LABELS_CASE.definitionPath.slice(0, -10);
  const { guide, guideError } = useCaseGuide(folder, "acceptance");
  const [data, setData] = useState<MaterialLabelsCaseDefinition | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    void fetchFile(MATERIAL_LABELS_CASE.definitionPath).then(file => {
      const result = JSON.parse(file.content) as MaterialLabelsCaseDefinition;
      if (result.id !== "no_material_labels_v1" || !Array.isArray(result.negative_anchors)) throw new Error("案例定义无效");
      if (active) setData({...result,fixture_root:MATERIAL_LABELS_CASE.definitionPath.slice(0,-10)});
    }).catch(err => { if (active) setError(err instanceof Error ? err.message : String(err)); });
    return () => { active = false; };
  }, []);
  const positive = mediaUrl("ai_videos/_internal/eval_examples/layout.png");
  const correctVideo = mediaUrl("ai_videos/edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/renders/exports/eval297_r2/elephant.zh.s1.34s.mp4");
  const image = data && mediaUrl(`${data.fixture_root}/${data.comparison.frame}`);
  return <article className="test-case-page">
    {(error || guideError) ? <p role="alert">{error || guideError}</p> : !data || !image || !guide ? <p role="status">正在读取案例定义…</p> : <>
      <CaseIntro guide={guide} examples={{
        correct: <><a className="test-case-frame" href={positive}><img src={positive} alt="正文没有素材性质提示" /></a>
          <a href={correctVideo}>播放正确示例所在视频</a></>,
        wrong: <><a className="test-case-frame" href={image}><img src={image} alt="发掘照片上方出现素材性质提示" /></a>
          <a href={mediaUrl(data.fixture_root+"/"+data.video)}>播放错误示例所在视频</a></>,
        note: "这里比较两版视频第 1 秒的原帧。整片验收还要逐段检查其余正文。",
      }} />
      <CaseGuide guide={guide} folder={folder} />
      <section className="test-case-data">
        <h2>边界示例 · 预期判定</h2>
        <table><thead><tr><th>情况</th><th>本规则预期</th></tr></thead><tbody>{data.boundary_examples.map(item => <tr key={item.scenario}><td>{item.scenario}</td><td>{EVAL_STATUS[item.expected]}</td></tr>)}</tbody></table>
        <p className="test-case-note">规则也覆盖：{data.forbidden_examples.join("、")}。本片未观察到“{data.not_observed_in_source.join("、")}”，不能将规则示例当成本片已发现的内容。</p>
        <details><summary>其他时间点的负例</summary><div className="eval-label-examples">{data.negative_anchors.slice(1).map(item => <figure key={item.shot}><img src={mediaUrl(`${data.fixture_root}/${item.frame}`)} alt={`负例原帧 · ${item.text}`} loading="lazy" /><figcaption>第 {item.timestamp} 秒 · {item.text}</figcaption></figure>)}</div></details>
        <details><summary>原始案例视频与来源</summary><video className="eval-case-video" controls preload="none" src={mediaUrl(`${data.fixture_root}/${data.video}`)} /><p><a href={mediaUrl(data.fixture_root+"/"+data.video)}>查看冻结原片</a></p><p>{data.video_metadata.duration_seconds} 秒 · 冻结原视频，未修复。</p></details>
        <details><summary>材料范围与限制</summary><ul>{data.limitations.map(item => <li key={item}>{item}</li>)}</ul><p>案例版本 v{data.version}</p></details>
      </section>
    </>}
  </article>;
}
