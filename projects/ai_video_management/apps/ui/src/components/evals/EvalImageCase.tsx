import { CaseRefs } from "./EvalCaseFlow";
import { CaseGuide, CaseIntro, useCaseGuide } from "./EvalCaseGuide";
import { useEffect, useState } from "react";
import { fetchFile, mediaUrl } from "../../api";
import type { Definition } from "./EvalRubric";


type ImageDefinition = Record<"id" | "source" | "frame", string> & {
  contrast?: {negative: string; positive: string};
  crop_label?: string; shot?: string; frame_number?: number; fps?: number; crop?: number[]; context?: string; context_label?: string;
};

export function EvalImageCase({item}: {item: {label: string; definitionPath: string}}): JSX.Element {
  const folder = item.definitionPath.slice(0, -10);
  const { guide, guideError } = useCaseGuide(folder, "review");
  const [data, setData] = useState<ImageDefinition>();
  const [rule, setRule] = useState<Definition>();
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    void fetchFile(item.definitionPath).then(async file => {
      const result = JSON.parse(file.content) as ImageDefinition;
      if (result.id !== item.definitionPath.split("/").at(-2) || !result.frame) throw new Error("案例定义无效");
      const dir = item.definitionPath.slice(0,-10);
      const local = (name: string) => {
        if (!/^[a-zA-Z0-9_-]+\.(png|mp4)$/.test(name)) throw Error("案例文件无效");
        return dir + "/" + name;
      };
      const rule = await fetchFile(dir + "/definition/rubric.json");
      const definition = JSON.parse(rule.content) as Definition & {frame:string};
      if (definition.frame !== result.frame) throw Error("评分规则与案例不匹配");
      result.frame=local(result.frame);
      result.source=mediaUrl(local(result.source));
      if (result.context) result.context=local(result.context);
      if (result.contrast && (!result.context || result.context === result.frame)) throw Error("正反例需使用两张独立图片");
      definition.frame=result.frame;
      if (active) { setRule(definition); setData(result); }
    }).catch(err => { if (active) setError(String(err)); });
    return () => { active = false; };
  }, [item.definitionPath]);
  if (error || guideError) return <p role="alert">{error || guideError}</p>;
  if (!data || !rule || guide?.kind !== "review") return <p role="status">正在读取案例定义…</p>;
  const frame = mediaUrl(data.frame);
  const video = data.frame_number !== undefined && data.fps;
  const time = video ? (data.frame_number! / video).toFixed(3) : "";
  const example = data.contrast && data.context ? data.context :
    data.id === "st13_v1" ? "ai_videos/_internal/eval_examples/wrist.png" :
    data.id === "st17_v1" ? "ai_videos/_internal/eval_examples/grip.png" : undefined;
  if (!example) return <p role="alert">当前案例没有绑定正确示例。</p>;
  const positive = mediaUrl(example);
  // A 和 B 来自不同剪辑。A 用源片的显示时间戳，不能套用 B 的帧率。
  const sourceA = data.id === "st2_v2" && data.contrast
    ? mediaUrl("ai_videos/xianjian_retake/episodes/ep01/scenes/s1/groups/g4/renders/20261221-135536_3d340637/ep1_s1_g4_3d340637.mp4")
    : undefined;
  return <article className="test-case-page">
    <CaseIntro guide={guide} examples={{
      correct: <a href={positive}><img className="case-evidence" src={positive}
        alt={data.contrast ? data.context_label : video ? "接触前手腕自然弯曲" : "握柄手与肩臂方向一致"}
        onError={() => setError("正确示例不可用")} /></a>,
      wrong: <a href={frame}><img className="case-evidence" src={frame} alt={video ? item.label : "持铲人转身回望"}
        onError={() => setError("错误示例不可用")} /></a>,
      note: data.contrast ? "正确示例为图 A，错误示例为图 B。两张图来自不同视频，分别审查。" :
        "正确示例取自另一帧，仅作姿势对照。本次评分仍以错误原图的检出情况为准。",
    }} />
    {!data.contrast && <details className="case-context"><summary>查看错误图局部放大</summary>
      <svg viewBox={data.crop?.join(" ") ?? "860 248 544 306"} width="100%" role="img" aria-label={video ? data.crop_label ?? "手部局部放大" : "同一帧中手指、手腕与肩背的连接"}>
        <image href={frame} width={video ? 1280 : 1672} height={video ? 720 : 941} />
      </svg>
    </details>}
    <section className="test-case-data">
      {!data.contrast && data.context && <details><summary>A · {data.context_label}（展开对照）</summary><CaseRefs at="archive" />
        <a href={mediaUrl(data.context)}><img width="100%" alt="图 A 拍前参考，两只手已接触" src={mediaUrl(data.context)}
          onError={() => setError("对照图不可用")} /></a></details>}
      {sourceA && <p><a href={sourceA + "#t=1.5"}>图 A 原视频 · 取帧时间 1.500 秒</a></p>}
      {video && <p><a href={data.source + "#t=" + time}>图 B 原视频 · 取帧时间 {time} 秒</a></p>}
      {!data.contrast && <details><summary>更新后的调度示意（不参与真人手部评分）</summary>
        <img width="100%" src={mediaUrl(item.definitionPath.slice(0,-10)+"/review.png")} alt="本例调度示意" /></details>}
    </section>
    <CaseGuide guide={guide} folder={folder} />
  </article>;
}
