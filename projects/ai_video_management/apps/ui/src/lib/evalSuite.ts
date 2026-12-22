import presentation from "../../../../../../specs/development/ai_video_management/_internal/eval_suite/presentation.json" with { type: "json" };
import registry from "../../../../../../specs/development/ai_video_management/_internal/eval_suite/admission.json" with { type: "json" };

import definitions from "../../../../../../specs/development/ai_video_management/_internal/eval_suite/definitions.json" with { type: "json" };

import reviews from "../../../../../../specs/development/ai_video_management/_internal/eval_suite/common_review.json" with { type: "json" };

const imageCategories: Record<string, string> = {
  anatomy: "人体结构与姿势", readability: "图文可读性", "empty-plate": "空景底图", color: "色彩一致性",
};

export const ADMISSION_VERSION = registry.version;
export const EVAL_ROOT = "/evals";
export const EVAL_MODULES = [
  { id: "dataset", label: "Test Case" },
  { id: "runner", label: "Runner" },
  { id: "report", label: "Report" },
] as const;

export const SUBJECTS: Record<string, string> = {
  image: "图片", prompt: "Prompt", request: "生成请求", package: "参考包",
  plan: "分镜与调度计划", video: "视频", timeline: "剪辑时间线", dialogue: "对白",
};

const oldPaths: Record<string, string[]> = {
  "visual-dominance": ["image-proportion"], "material-disclosure": ["no-material-labels"],
  "grip-direction": ["st17", "spatula-grip"], "occluded-limb": ["st2", "resting-arm"],
  "wrist-axis": ["st13", "wrist-contour"],
};

export const CASE_CONTRACTS = registry.cases.map(binding => {
  const { dataset, defect } = binding;
  const rule = definitions[defect as keyof typeof definitions];
  const folder = "ai_videos/_internal/eval_cases/" + dataset;
  const aliases = (oldPaths[defect] ?? (rule.grader === "paired" ? [dataset] : []))
    .map(slug => EVAL_ROOT + "/dataset/" + slug);
  const basis = reviews[defect as keyof typeof reviews].basis;
  const category = rule.subject === "image" && imageCategories[basis]
    ? { id: basis, label: imageCategories[basis], path: EVAL_ROOT + "/dataset?subject=image&category=" + basis }
    : undefined;
  const brief = presentation[rule.id as keyof typeof presentation];
  return { ...rule, category, dataset, defect, case: binding.case, slug: dataset, folder, brief, summary: brief.question,
    path: EVAL_ROOT + "/dataset/" + rule.id, aliases, legacyPath: aliases[0], definitionPath: folder + "/case.json" };
}).sort((a, b) => a.id.localeCompare(b.id));
export type PublicCase = typeof CASE_CONTRACTS[number];
export function findCase(path: string) {
  return CASE_CONTRACTS.find(item => item.path === path || item.aliases.includes(path));
}
export const FIRST_TEST_CASE = {
  ...CASE_CONTRACTS.find(c => c.defect === "visual-dominance")!,
  resultPath: "edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_results/visual_first/latest.json",
};
export const MATERIAL_LABELS_CASE = CASE_CONTRACTS.find(c => c.defect === "material-disclosure")!;
export const ST17_CASE = CASE_CONTRACTS.find(c => c.defect === "grip-direction")!;
export const IMAGE_CASES = CASE_CONTRACTS.filter(c => c.subject === "image" && c.task === "detection"
  && c.defect !== "grip-direction" && c.dataset !== FIRST_TEST_CASE.dataset);
export const INDEPENDENT_CASES = CASE_CONTRACTS.filter(row => row.grader === "paired");
export type IndependentCase = typeof INDEPENDENT_CASES[number];
export const EVAL_TEST_CASES = CASE_CONTRACTS;
export const CASE_GROUPS = Object.entries(SUBJECTS).map(([subject, label]) => {
  const items = EVAL_TEST_CASES.filter(item => item.subject === subject);
  const categories = new Map(items.map(item => [item.category?.id, item.category]));
  const sections = Array.from(categories.values(), category => ({
    category, cases: items.filter(item => item.category?.id === category?.id),
  }));
  return {subject, label, items, sections};
}).filter(group => group.items.length);

export interface MaterialLabelsCaseDefinition {
  id: string; version: string; rule: string; aspect_ratio_scope: string; exception: string; not_targeted: string;
  fixture_root: string; video: string; source_preview: string; expectation: string; forbidden_examples: string[];
  video_metadata: { width: number; height: number; duration_seconds: number };
  negative_anchors: { shot: string; timestamp: number; frame: string; text: string }[];
  grading: { status: string; criterion: string }[];
  boundary_examples: { expected: string; scenario: string }[];
  not_observed_in_source: string[]; limitations: string[];
  comparison: { frame: string; mask_rect_xyxy: number[]; mask_color: string; note: string };
}

export interface EvalRunSummary { id: string; name: string; created_at: string }

const runDate = new Intl.DateTimeFormat("en-CA", { timeZone: "Asia/Shanghai", year: "numeric", month: "2-digit", day: "2-digit" });
const runTime = new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Shanghai", hour: "2-digit", minute: "2-digit", second: "2-digit", hour12: false });
export function evalRunTime(value: string): string {
  return Number.isFinite(Date.parse(value)) ? runTime.format(new Date(value)) : "时间未知";
}
export function evalRunDateTime(value: string): string {
  return Number.isFinite(Date.parse(value)) ? new Date(value).toLocaleString("zh-CN", { timeZone: "Asia/Shanghai", hour12: false }) + "（北京时间）" : "时间未知";
}
export function groupEvalRuns(runs: EvalRunSummary[]): { date: string; runs: EvalRunSummary[] }[] {
  const groups = new Map<string, EvalRunSummary[]>();
  const timestamp = (value: string) => Number.isFinite(Date.parse(value)) ? Date.parse(value) : -Infinity;
  for (const run of [...runs].sort((a, b) => timestamp(b.created_at) - timestamp(a.created_at) || a.id.localeCompare(b.id))) {
    const date = Number.isFinite(Date.parse(run.created_at)) ? runDate.format(new Date(run.created_at)) : "日期未知";
    groups.set(date, [...(groups.get(date) ?? []), run]);
  }
  return Array.from(groups, ([date, items]) => ({ date, runs: items }));
}

export interface EvidenceSource { id: string; path: string; sha256: string }
export interface EvalObservation { id: string; shots: string[]; statement: string; viewer_effect: string; issue_code: string | null; source_id: string; pointer: string; observer: string; observed_at: string | null }
export interface EvalMeasurement { id: string; name: string; value: number | null; unit: string; status: "measured" | "derived" | "not_measured"; method: string; formula: string; inputs: Record<string, unknown>; source_ids: string[]; limitations: string[] }
export interface EvalEvidence { id: string; run_id: string; trial_id: string; run_revision: number; recorded_at: string; capture_mode: string; observations: EvalObservation[]; measurements: EvalMeasurement[]; sources: EvidenceSource[]; notes: string[]; output_sha256: string; output_source_id: string }
export interface VisualGraderDefinition { id: string; version: string; name: string; focus_shot: string; defect_code: string; measurement_id: string; description: string }
export interface EvalAssessment { id: string; evidence_id: string; created_at: string; kind: string; target_rerun: boolean; definition: VisualGraderDefinition; definition_sha256: string; implementation_sha256: string; implementation_path?: string; status: string; checks: { id: string; name: string; status: string; evidence: string }[] }
export interface EvalDecision {
  trial_id: string; status: string; task?: string; reason: string;
  evidence_id?: string; measurement_id?: string; checks: EvalAssessment["checks"];
}
export interface EvalRunDetails {
  blind_evaluation?: {status: "not_applicable" | "inconclusive"; reason: string};
  measurement_error?: boolean;
  measurements?: import("../components/evals/EvalMeasurement").MeasurementReplay[];
  validation_score?: {
    samples?: Record<"before" | "after", {accepted: boolean | null; frames?: {
      image_kind: string; real_people: number | null; mannequins: number | null; colors: string[]; evidence: string;
    }[]}>;
    status: string; score: number | null; threshold?: number;
    dimensions: {id: string; name: string; points: number | null; max: number; evidence: string}[];
  } | null;
  rubric?: import("../components/evals/EvalRubric").RubricRecords;
  run: {
    id: string; name: string; revision: number; created_at: string; status: string; repetitions: number; fingerprint: string;
    dataset: { id: string; name: string; version: string; cases: { id: string; name: string; input: string; reference: string }[] };
    target: { id?: string; name: string; version: string; provider: string; model: string; prompt: string; tools: string[]; parameters: Record<string, unknown>; notes: string };
    trials: { id: string; status: string; error?: string; judgements?: { grader_id: string; reviewer: string; evidence: string; status: string }[]; output: string | null; trace: string; latency_ms: number | null; cost: number | null }[];
  };
  report: { gate: string; original_gate?: string | null; first_pass_rate?: number | null; pass_rate?: number | null; decisions: EvalDecision[]; planned: number; submitted: number; decided: number; total: number; counts: Record<string, number> };
  evidence_status: string;
  evidence_records: EvalEvidence[];
  assessments: EvalAssessment[];
}

export function evalCasePath(run: EvalRunDetails["run"]): string {
  const matches = CASE_CONTRACTS.filter(c => c.dataset === run.dataset.id && run.dataset.cases.some(s => s.id === c.case));
  if (matches.length === 1) return matches[0].path;
  if (run.dataset.id === "elephant_production_regression_455") {
    return CASE_CONTRACTS.find(c => c.defect === "visual-composition")!.path;
  }
  const configured = findCase(String(run.target.parameters.case_path ?? ""));
  if (configured) return configured.path;
  if (run.dataset.id === "no_material_labels_v1") return MATERIAL_LABELS_CASE.path;
  if (run.dataset.id === FIRST_TEST_CASE.dataset) return FIRST_TEST_CASE.path;
  return `${EVAL_ROOT}/dataset`;
}

export const EVAL_STATUS: Record<string, string> = { inconclusive: "无法判定", not_applicable: "不适用", pass: "通过", fail: "未通过", pending: "待审", invalid: "记录失效", measured: "实测", derived: "推导", not_measured: "未测", retrospective: "事后补录", at_execution: "运行时采集" };
