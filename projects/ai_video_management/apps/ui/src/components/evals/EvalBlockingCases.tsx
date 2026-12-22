import { CaseRefs } from "./EvalCaseFlow";
import { imageKinds } from "./EvalAdmission";
import { CaseGuide, CaseIntro, useCaseGuide, validImage } from "./EvalCaseGuide";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { fetchFile, mediaUrl } from "../../api";
import { type IndependentCase } from "../../lib/evalSuite";
type Side = { image: string; prompt?: string; title: string; reference?: string };
interface Snapshot { id: string; before: Side; after: Side }
export function EvalBlockingCase({item}: {item:IndependentCase}): JSX.Element {
  const { guide, guideError } = useCaseGuide(item.folder, "pair");
  const [data,setData] = useState<Snapshot>();
  const [error,setError] = useState("");
  useEffect(() => {
    let current = true;
    void fetchFile(item.folder+"/case.json").then(file => {
      const r: Snapshot = JSON.parse(file.content);
      if (r.id !== item.slug || !validImage("before", r.before.image) || !validImage("after", r.after.image)
          || (["before","after"] as const).some(k => r[k].reference !== undefined && !validImage(k, r[k].reference!)))
        throw Error("证据不属于当前案例");
      if (current) setData(r);
    }).catch(e => { if(current) setError(String(e)); });
    return () => { current=false; };
  }, [item]);
  if (error || guideError) return <p role="alert">{error || guideError}</p>;
  if (!data || guide?.kind !== "pair") return <p role="status">加载独立案例…</p>;
  const example = (key: "before" | "after") => {
    const side = data[key];
    const before = key === "before";
    // 旧版偏色样本的基准路径由脚本约定，未写入 case.json。
    const reference = side.reference ?? (item.slug === "set-match" ? key + "/reference.png" : undefined);
    const textFirst = item.subject === "prompt" || item.subject === "request";
    const src = mediaUrl(item.folder + "/" + guide.images[key]);
    const alt = item.label + (before ? "负例" : "正例");
    const prompt = side.prompt && <div className="case-original-prompt">
      <b>原始提示词</b>{item.subject !== "prompt" && <small>　仅供阅读，脚本不判断提示词内容。</small>}
      <pre className="case-prompt" aria-label={alt + "原文"}>{side.prompt}</pre>
    </div>;
    if (item.slug === "asset-origin") {
      const portrait = mediaUrl(item.folder + "/" + key + "/pack/portrait.jpg");
      return <div className="case-usage">
        <figure>
          <a href={portrait}><img className="case-evidence" src={portrait} alt="图一：同一人物的正面、侧面和背面" /></a>
          <figcaption><b>图一 · 定妆照</b><CaseRefs at="portrait" repeat={before} /><span>允许用途　人物外貌</span><strong>实际用途　人物外貌</strong></figcaption>
        </figure>
        <figure>
          <a href={src}><img className="case-evidence" src={src} alt="图二：白、绿人偶隔着柜台相对站立" /></a>
          <figcaption><b>图二 · 站位图</b><CaseRefs at="layout" repeat={before} /><span>允许用途　两人站位</span>
            <strong>实际用途　{before ? "人物外貌" : "两人站位"}</strong></figcaption>
        </figure>
        {prompt}
      </div>;
    }
    const picture = <a href={src}><img className="case-evidence" src={src} alt={alt} /></a>;
    return <>
      {!textFirst && reference && <><p>基准画面</p><CaseRefs at="reference" repeat={before} />
        <a href={mediaUrl(item.folder + "/" + reference)}>
          <img className="case-evidence" src={mediaUrl(item.folder + "/" + reference)} alt={alt + "基准画面"} />
        </a><p>待测画面</p><CaseRefs at="picture" repeat={before} /></>}
      {guide.inventory ? guide.inventory[key].map((frame, i) => {
        const url = mediaUrl(item.folder + "/" + frame.file);
        return <div key={frame.file}>
          <a href={url}><img className="case-evidence" src={url} alt={alt + "第" + (i + 1) + "格"} /></a>
          <p>第 {i+1} 格 · {imageKinds[frame.image_kind]} · 真人 {frame.real_people} · 白模 {frame.mannequins}
            {item.slug === "role-ink" && frame.colors.length > 0 && "（" + frame.colors.join("、") + "）"}</p>
        </div>;
      }) : !textFirst && guide.imageRole === "evidence" && picture}
      {prompt}
      {(textFirst || guide.imageRole !== "evidence") && <details>
        <summary>{textFirst ? "查看提示词示意图（不计分）" :
          guide.imageRole === "context" ? "查看场面示意（不计分）" :
          before ? "查看改名后混入的图片" : "查看包外的比对原图"}</summary>
        {picture}
      </details>}
    </>;
  };
  return <article className="test-case-page">
    <CaseIntro guide={guide} examples={{correct: example("after"), wrong: example("before"),
      note: guide.inventory ? "参考标注只供核对，盲审时隐藏。画面边缘可辨认的人物也要计数。" : undefined}} />
    <CaseGuide guide={guide} folder={item.folder} />
    <Link to="/evals/dataset">返回 Test Case</Link>
  </article>;
}
