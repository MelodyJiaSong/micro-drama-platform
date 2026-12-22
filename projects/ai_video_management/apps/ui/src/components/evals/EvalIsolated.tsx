import { useEffect, useState } from "react";
import { Link, Navigate } from "react-router-dom";
import { fetchFile } from "../../api";
import { CASE_CONTRACTS } from "../../lib/evalSuite";
import registry from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/admission.json" with {type: "json"};
import targets from "../../../../../../../specs/development/ai_video_management/_internal/eval_suite/isolated_targets.json" with {type: "json"};

export function isolatedTarget(id: string) {
  return Object.hasOwn(targets, id) ? targets[id as keyof typeof targets] : undefined;
}
type Report = {
  id: string; case: string; kind: string; target: string; finished: string; seal: string;
  attempts: {after:boolean; before:boolean}[];
  replies: {round:number; side:"before"|"after"; message:string; binding:string}[];
  assessment: {score:number; threshold:number; status:string; dimensions:{name:string;points:number;max:number}[]};
};

function IsolatedReport({id}: {id: string}) {
  const [report, setReport] = useState<Report>();
  const [message, setMessage] = useState("正在读取本机结果…");
  const item = CASE_CONTRACTS.find(c => c.id === id)!;
  const python = isolatedTarget(id) === "python";
  useEffect(() => {
    let active = true;
    void fetchFile("ai_videos/_internal/eval_runs/isolated/" + id + ".json").then(file => {
      const value: Report = JSON.parse(file.content);
      const seal = registry.cases.find(r => r.defect === item.defect)?.seal;
      if (!seal || value.seal !== seal || value.case !== id || value.kind !== isolatedTarget(id) ||
          !/^[0-9a-f]{32}$/.test(value.id) || value.attempts?.length !== 2 ||
          value.replies?.length !== 4 || !Array.isArray(value.assessment?.dimensions) ||
          value.replies.some(r => ![1,2].includes(r.round) || !["before","after"].includes(r.side)
            || typeof value.attempts[r.round-1]?.[r.side] !== "boolean")) {
        throw new Error("不匹配");
      }
      if (active) setReport(value);
    }).catch(() => { if (active) setMessage("本机没有可读取的当前版本结果。"); });
    return () => {active = false;};
  }, [id, item]);
  return <>
    <h2>{id} · {item.label}</h2>
    <p>{python ? "只测试生产函数 tools.reference_use.accepts 的用途判断。空文件系统，禁止打开文件和创建网络连接。" :
      "本机 DeepSeek R1 单轮审查。使用制作规则库的物理、人物、连续性与提示词通用要求。每次重新启动模型，只开放内部回环，无工具或历史。"}</p>
    <p>两组各跑两轮，每次只收到一份匿名输入。以下展示最近保存的本机结果。页面只读，打开不会运行模型。</p>
    <Link to={item.path + "#case-flow"}>查看本例流程</Link>
    {!report ? <p role="status">{message}</p> : <section aria-label="隔离执行结果">
      <h2>{report.assessment.status.toUpperCase()} · {report.assessment.score} / 100　通过线 {report.assessment.threshold}</h2>
      <p>{report.target}　{new Date(report.finished).toLocaleString("zh-CN")}</p>
      <p>{report.assessment.dimensions.map(d => d.name + " " + d.points + "/" + d.max).join("　")}</p>
      <div className="eval-data-scroll"><table>
        <thead><tr><th>轮次</th><th>管理端标记</th><th>实际判定</th><th>原始答复</th></tr></thead>
        <tbody>{report.replies.map(r => {
          const accepted = report.attempts[r.round - 1][r.side];
          return <tr key={r.binding}><td>{r.round}</td><td>{r.side === "before" ? "错误样本" : "正确样本"}</td>
            <td>{accepted ? "放行" : "拦截"}</td><td>{r.message || JSON.stringify({accepted})}</td></tr>;
        })}</tbody>
      </table></div>
      <p>结果仅对应以上执行目标。页面展示本机副本，复核原始请求、环境、答复和评分请在项目目录运行以下命令。</p>
      <pre>python -m apps.case_admission_job.isolated_run --verify {report.id}</pre>
    </section>}
    <h3>执行入口</h3>
    <pre>python -m apps.case_admission_job.isolated_run --case {id}</pre>
  </>;
}

export function EvalIsolated({id}: {id?:string}) {
  if (id && !isolatedTarget(id)) return <Navigate replace to="/evals/isolated"/>;
  return <article className="test-case-page test-case-data">
    <h1>隔离盲测</h1>
    <nav className="case-filter">{CASE_CONTRACTS.filter(c => isolatedTarget(c.id)).map(c =>
      <Link key={c.id} to={"/evals/isolated/" + c.id} aria-current={c.id === id ? "page" : undefined}>
        {c.id} · {isolatedTarget(c.id) === "python" ? "Python" : "文本"}</Link>)}</nav>
    {id ? <IsolatedReport key={id} id={id}/> : <p>选择上方用例查看目标、运行命令和已有结果。仅列出已接入的执行器。视觉模型尚未接入。</p>}
  </article>;
}
