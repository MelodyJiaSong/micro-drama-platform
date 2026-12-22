import { useEffect, useState } from "react";
import { useParams, useSearchParams } from "react-router-dom";
import { type EvalRunDetails, type EvalRunSummary } from "../../lib/evalSuite";

export function useEvalDetails(): { data: EvalRunDetails | null; error: string } {
  const [params] = useSearchParams();
  const { module, caseId } = useParams();
  const runId = module === "runner" ? caseId : params.get("run");
  const baseline = params.get("baseline");
  const [data, setData] = useState<EvalRunDetails | null>(null);
  const [error, setError] = useState("");
  useEffect(() => {
    let active = true;
    setData(null); setError("");
    void (async () => {
      let id = runId;
      if (!id) {
        const list = await fetch("/api/evals", { cache: "no-store" });
        if (!list.ok) throw new Error("读取运行列表失败");
        const result = await list.json() as { runs: EvalRunSummary[] };
        id = result.runs[0]?.id;
        if (!id) throw new Error("尚无评测运行记录");
      }
      const response = await fetch(`/api/evals/runs/${encodeURIComponent(id)}${baseline ? "?baseline=" + encodeURIComponent(baseline) : ""}`, { cache: "no-store" });
      if (!response.ok) throw new Error("读取执行记录失败");
      const result = await response.json() as EvalRunDetails;
      if (result.run?.id !== id || !Array.isArray(result.report?.decisions)) throw new Error("运行编号不符或服务未提供复核结论，请检查后端版本。");
      if (!Array.isArray(result.evidence_records) || !Array.isArray(result.assessments)) throw new Error("后端尚未提供观察、测量和重评记录，请检查后端版本。");
      if (active) setData(result);
    })().catch(err => { if (active) setError(err instanceof Error ? err.message : String(err)); });
    return () => { active = false; };
  }, [runId, baseline]);
  return { data, error };
}
