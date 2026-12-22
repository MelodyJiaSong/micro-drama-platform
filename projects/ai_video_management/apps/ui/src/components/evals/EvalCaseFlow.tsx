import { useEffect, useState } from "react";
import { Link, useLocation } from "react-router-dom";
import { findCase, type PublicCase } from "../../lib/evalSuite";
import { isolatedTarget } from "./EvalIsolated";
import { FLOW_SOURCES, type MaterialSection } from "../../lib/evalCaseFlows";
import profiles from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/measurements.json" with { type: "json" };
import policies from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/scoring.json" with { type: "json" };
import replays from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/replays.json" with { type: "json" };
import "./EvalCaseFlow.css";

type Section = MaterialSection | "measure" | "scale" | "threshold" | "answer" | "step";
type Element = { id: number; title: string; text: string; section: Section };
type Step = { title: string; env: string; input: Element[]; output: Element; note: string };

export function caseDiagram(row: PublicCase) {
  const source = FLOW_SOURCES[row.id as keyof typeof FLOW_SOURCES];
  const profile = profiles[row.defect as keyof typeof profiles];
  const policy = policies[row.scoring as keyof typeof policies];
  const elements: Element[] = [];
  function add(title: string, text: string, section: Section = "step") {
    const element = {id: elements.length + 1, title, text, section};
    elements.push(element);
    return element;
  }
  const displayOnly = (source.displayOnly ?? []).map(([title, text, section = "correct"]) => add(title, text, section));
  const inputs = source.inputs.map(([title, text, section = "examples"]) => add(title, text, section));
  const local = (source.local ?? []).map(([title, text, section = "evidence"]) => add(title, text, section));
  const script = profile.method === "attempts";
  const inventory = profile.method === "inventory";
  const extract = profile.method === "extract";
  const packet = source.packet ? add("匿名输入", source.packet) : undefined;
  const saved = replays[row.dataset as keyof typeof replays];
  const attempts = script ? saved.observations.map((o, i) =>
    "第" + (i+1) + "轮：反例" + (o.before ? "放行" : "拦截") + "、正例" + (o.after ? "放行" : "拦截")).join("；") : "";
  const result = add(script ? "两轮记录" : inventory ? "逐图原答" : extract ? "原始审查记录" : "原始输出",
    source.response + (attempts ? " " + attempts + "。" : ""));
  const fields = Object.values(profile.categories).flat();
  const spec = add("测量项", fields.length + " 项 · " + (script ? "两组样本各两轮的实际放行状态。" :
    fields.slice(0, 3).map(f => f.question).join("、") + (fields.length > 3 ? "等。" : "。")), "measure");
  const facts = add("测量记录", script ? "按样本和轮次保存 4 个布尔值，放行记为 true，拦截记为 false。" :
    inventory ? "逐图保存图片类型、真人数、白模数与证据。看不清的值保留为未知。" :
    extract ? "每一项保留原文位置、观察值与证据。未提及和无法确定分开记录。" :
    "解析后记录顶层类型、shots 类型和 duration 是否存在。");
  const answer = add("评分依据", script ? "错误样本应拦截，正确样本应放行。两轮结果应一致。" :
    inventory ? "按各图的参考标注核对分类、人数和处理结果。" : row.expectation, "answer");
  const dimensions = policy.dimensions.map(d => d.name + " " + d.weight + " 分").join("、");
  const rubric = add("分档与权重", dimensions + "。", "scale");
  const points = add("分项得分", "各维度的命中档位、分数和证据。" + (script && saved.observations.every(o => !o.before && o.after)
    ? " 这两轮记录满足全部满分条件。" : ""));
  const criteria = add("通过条件", "总分至少 " + policy.threshold + " 分。关键项须满分：" +
    policy.dimensions.filter(d => d.critical).map(d => d.name).join("、") + "。", "threshold");
  const verdict = add("评估结果", "总分与通过、失败或无法判定。" + (row.id === "TC-0023" ? "本例仅用于程序校准。" : "本地结果仅供诊断。"));
  const steps: Step[] = [
    {title: source.operation, env: script ? "本机 Python · 两轮复跑" : "管理端 · 读取已有记录",
      input: [...inputs, ...local], output: result,
      note: script ? "每轮用新的临时目录，脚本能读到两组材料。这里展示已存记录。" :
        "按材料核对已有输出的来源，页面不会向模型发送请求。"},
    {title: "测量并保存证据", env: extract ? "独立观察记录 + Python" : "本机 Python",
      input: [result, spec], output: facts, note: "只按测量项提取事实，不读取评分依据和权重。"},
    {title: "逐项评估", env: "评分端 · Python", input: [facts, answer, rubric], output: points,
      note: "核验记录后按证据选档。评分依据仅在管理端使用。"},
    {title: "按门槛裁决", env: "评分端 · Python", input: [points, criteria], output: verdict,
      note: "缺证时保留未知。测量和评分是代码分步，本机没有强制进程隔离。"},
  ];
  const target = isolatedTarget(row.id);
  const preview = packet && {title: "单份输入预检", env: "管理端 · 每次只取一侧", input: inputs, output: packet,
    note: target ? "核对批准的输入摘要。匿名包不含编号、对照标签和评分规则。" :
      row.subject === "image" ? "未接入对应的视觉模型，禁止派发。" : "未绑定该用例的隔离验证器，禁止派发。"};
  const isolated: Step[] = [];
  if (target && packet) {
    const python = target === "python";
    const raw = add("独立原答", python ? "生产函数每次只返回是否接受该组用途。" : "仅保留本次放行状态及模型引用的事实。");
    const evidence = add("隔离测量", "分别验证四份请求与回执，按两组两轮记录实际放行状态。");
    const grades = add("隔离得分", "只对本次独立原答按各维度分档。");
    const decision = add("隔离结论", "本次目标版本的得分与裁决，与本地脚本的复跑结果分开记录。");
    isolated.push({title: python ? "执行生产用途判断" : "单轮审查原文", env: python ? "Python · seccomp" : "本地 DeepSeek R1",
      input: [packet], output: raw, note: python ? "空根目录，禁用文件和网络。两组各两轮，每次重新创建沙箱。" :
        "每次新进程，只收到统一的制作规则和一份原文。无工具、外网或共享历史。"},
      {title:"校验并测量", env:"控制端 · Python", input:[raw,spec], output:evidence, note:"缺原答、环境不符或证据不全就停止。"},
      {title:"分档评分", env:"评分端 · Python", input:[evidence, answer, rubric], output:grades, note:"独立复算，不借用本地诊断分。"},
      {title:"裁决", env:"评分端 · Python", input:[grades,criteria], output:decision, note:"按本次记录保存结果。"});
  }
  return {elements, displayOnly, steps, preview, isolated, answer};
}

function Backlink({item, repeat}: {item: Element; repeat?: boolean}) {
  return <Link className="cf-back" id={repeat ? undefined : "case-part-" + item.id}
    to={"#case-item-" + item.id} aria-label={`返回要素 ${item.id} · ${item.title}`}
    title={`返回清单 · ${item.title}`}>要素 {item.id} ↩</Link>;
}

// 说明、材料和分档与流程图共用同一套编号。两栏共有的材料只在第一栏设置跳转目标。
export function CaseRefs({at, repeat}: {at: Exclude<Section, "step">; repeat?: boolean}) {
  const row = findCase(useLocation().pathname);
  if (!row) return null;
  const {elements} = caseDiagram(row);
  return <>{elements.filter(item => item.section === at).map(item =>
    <Backlink key={item.id} item={item} repeat={repeat} />)}</>;
}

export function EvalCaseFlow({row}: {row: PublicCase}) {
  const {elements, steps, preview, isolated} = caseDiagram(row);
  const [focus, setFocus] = useState<number>();
  const {hash, key} = useLocation();
  useEffect(() => {
    if (!/^#case-(flow|assessment|(?:item|part)-[1-9]\d*)$/.test(hash)) return;
    const target = document.getElementById(hash.slice(1));
    if (!target) return;
    for (let el = target.parentElement; el; el = el.parentElement) {
      if (el instanceof HTMLDetailsElement) el.open = true;
    }
    target.focus({preventScroll: true});
    target.scrollIntoView?.({block: "start"});
  }, [hash, key, row.id]);
  function number(item: Element) {
    return <button type="button" key={item.id} aria-pressed={focus === item.id}
      aria-label={item.id + " " + item.title} title={item.text}
      onClick={() => setFocus(focus === item.id ? undefined : item.id)}>{item.id}</button>;
  }
  function node(step: Step) {
    return <li key={step.title} className={[...step.input, step.output].some(i => i.id === focus) ? "is-related" : ""}>
      <h4>{step.title}</h4><small>{step.env}</small>
      <div className="cf-io">
        <div aria-label="输入"><b>输入</b>{step.input.map(number)}</div>
        <span aria-hidden="true">→</span>
        <div aria-label="输出"><b>输出</b>{number(step.output)}</div>
      </div>
      <div className="cf-note">{step.note}</div>
      <div className="cf-output"><b>{step.output.title}</b><Backlink item={step.output} />
        <div>{step.output.text}</div></div>
    </li>;
  }
  const selected = focus && elements[focus - 1];
  return <section id="case-flow" className="case-flow" aria-label="本例执行流程">
    <div className="cf-heading"><h2>本例执行流程 · {row.id}</h2><Link to="/evals/flow">查看全套流程与隔离说明</Link></div>
    <div className="cf-hint">点要素名称跳到对应内容，点「要素编号 ↩」返回清单。点数字高亮相关步骤。</div>
    <div className="cf-layout">
      <div>
        <h3>要素清单</h3>
        <ol className="cf-items">{elements.map(item =>
          <li id={"case-item-" + item.id} tabIndex={-1} key={item.id} className={focus === item.id ? "is-related" : ""}>
            {number(item)}<Link to={"#case-part-" + item.id} aria-label={`查看要素 ${item.id} · ${item.title}`}>
              <b>{item.title}</b><span>{item.text}</span>
            </Link>
          </li>)}</ol>
      </div>
      <div>
        <h3>本地诊断</h3>
        <div className="cf-selection" role="status">{selected && <><b>{selected.id} · {selected.title}</b>　{selected.text}</>}</div>
        <ol className="cf-steps">{steps.map(node)}</ol>
        <h3>隔离盲测 · {isolated.length ? "已接入" : "未启用"}</h3>
        {isolated.length > 0 && <Link to={"/evals/isolated/" + row.id}>查看隔离结果与执行命令</Link>}
        {preview ? <ol className="cf-steps cf-preview">{node(preview)}{isolated.map(node)}</ol> :
          <div className="cf-blocked">{row.id === "TC-0023" ? "正例复用了基准图，只能校准。" : "该版本没有获批的独立双侧输入。"}不生成匿名请求。</div>}
      </div>
    </div>
  </section>;
}
