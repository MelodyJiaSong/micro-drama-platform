import { ApiError } from "../types";

export type ModuleId = "story" | "filming" | "prompts";
/** Stages after Prompt 编译与出片 are placeholders until designed: no episode documents yet. */
export type PlaceholderStageId = "edit" | "sound" | "delivery";
export type StageId = ModuleId | PlaceholderStageId;
export const PLACEHOLDER_STAGES: PlaceholderStageId[] = ["edit", "sound", "delivery"];
export const isPlaceholderStage = (id: string | null): id is PlaceholderStageId => PLACEHOLDER_STAGES.includes(id as PlaceholderStageId);
export interface Shot {
  id: string;
  duration: number;
  action: string;
  camera: string;
  dialogue: string;
  characterPackages?: Record<string, string>;
  cast: string[];
  blocking: string;
  beats: string;
  lighting: string;
  /** Story props in frame by prop key (`p475`); each prop's anchor image joins the 参考 line (follow-up 231). */
  props?: string[];
  background?: string;
}
export interface FilmingScene {
  id: string;
  background: string;
  location: string;
  time: string;
  purpose: string;
  shots: Shot[];
}
/** An original reference bound to the selected shot, in actual upload order. */
export interface PromptRef {
  asset: string;
  assetVersion: string;
  tag: string;
  kind: "image" | "video" | "audio";
  role: string;
  path: string;
  sha256: string;
}
export interface PromptScene {
  id: string;
  shots: { id: string; text: string; promptPath?: string; problem?: string; refs?: PromptRef[] }[];
}
export interface ModuleContent {
  brief?: string;
  text?: string;
  scenes?: FilmingScene[] | PromptScene[];
}
export interface WorkflowModule {
  id: ModuleId;
  label: string;
  status: "empty" | "draft" | "approved" | "stale" | "blocked" | "registered";
  etag: string;
  revision: string;
  input_revision: string | null;
  source_revision: string | null;
  can_edit: boolean;
  problem?: string;
  content: ModuleContent;
}
export interface EpisodeWorkflow {
  episode_path: string;
  modules: WorkflowModule[];
  shot_keys: Record<string, Record<string, string>>;
  renders?: Record<string, ShotTake[]>;
  /** 每镜现行首帧图（故事板审阅，follow-up 336）：path 为空＝还没出；mtime（毫秒）做图片缓存版本号。 */
  first_frames?: Record<string, { path: string; mtime: number; prompt: string }>;
}
/** One generation of a shot: its folder under renders/ with the video, record and review (follow-up 230). */
export interface ShotTake {
  id: string;
  path: string;
  videos: string[];
  review: string;
  review_path: string;
  review_status: string;
  /** stage: draft＝低价草稿（仅记录用户审看结论），final＝正式条，from_take＝它出自哪条草稿（follow-up 265） */
  generation: { submit_id?: string; model?: string; stage?: "draft" | "final"; duration_s?: number; ratio?: string; resolution?: string;
    credits?: number; downloaded_at?: string; from_take?: string };
  prompt_path: string;
}

async function read<T>(response: Response): Promise<T> {
  const data = await response.json();
  if (!response.ok) throw new ApiError(response.status, data.detail?.message || `HTTP ${response.status}`, data.detail);
  return data as T;
}

export async function loadWorkflow(path: string): Promise<EpisodeWorkflow> {
  return read(await fetch(`/api/episode-workflow?episode_path=${encodeURIComponent(path)}`, { cache: "no-store" }));
}

/** 记录条的审看结论。生成仍按当前批次单独授权。 */
export async function judgeTake(takePath: string, verdict: "通过" | "不通过"): Promise<{ review_status: string }> {
  return read(await fetch("/api/shot-take/verdict", {
    method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ take_path: takePath, verdict }),
  }));
}
