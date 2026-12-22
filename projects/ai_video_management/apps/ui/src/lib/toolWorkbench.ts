export type ToolAction = "help" | "modes" | "voices" | "prepare" | "submit" | "query" | "generate";
export type CreationMode = "image" | "video" | "music" | "audio" | "audio_omni" | "avatar" | "action";

export interface ToolDefinition {
  tool_id: string;
  name: string;
  path: string;
  category: string;
  summary: string;
  details: string;
  when_to_use: string;
  cost: string;
  usage: string;
  example: string;
  runnable: boolean;
  actions: ToolAction[];
  support: string;
  support_note: string;
}

export interface ToolCatalog {
  tools: ToolDefinition[];
  categories: string[];
  total: number;
  authorization_phrase: string;
  login_required: boolean;
  login_hint: string;
  session_state: "missing" | "needs_login" | "cached" | "configured" | "ready";
  session_server_verified: boolean;
  image_available: boolean;
}

export interface ToolRunResult {
  tool_id: string;
  action: ToolAction;
  exit_code: number;
  stdout: string;
  stderr: string;
  duration_ms: number;
  timed_out: boolean;
  result?: {
    modes?: { mode: string; model_key: string; status: string; scope: string; parameters: string[] }[];
    known_gaps?: string[];
    voices?: { id: string; name: string; item_platform: number; supported_model_keys: string[] }[];
    count?: number;
    snapshot?: string;
  } | null;
}

export interface ToolArtifact {
  name: string;
  kind: "audio" | "video" | "image";
  submit_id: string;
}

export interface CreationTaskResult {
  operation: "prepare" | "submit" | "query";
  mode: CreationMode;
  submit_id: string;
  sent: boolean;
  result: Record<string, unknown>;
  target: string;
  next_action: string;
  warnings: string[];
  artifacts: ToolArtifact[];
}

export interface ToolSessionResult {
  state: "ready";
  server_verified: boolean;
  message: string;
}

export interface CodexImageResult {
  task_id: string;
  path: string;
  thread_id: string | null;
  cost: string;
}

export function toolArtifactUrl(artifact: ToolArtifact): string {
  return `/api/tools/artifact?submit_id=${encodeURIComponent(artifact.submit_id)}&name=${encodeURIComponent(artifact.name)}`;
}

export type FieldKind = "text" | "textarea" | "number" | "select" | "json" | "tags";
export interface ModeField {
  key: string;
  label: string;
  kind: FieldKind;
  value: string;
  placeholder?: string;
  help?: string;
  choices?: string[];
}

export const MODE_LABELS: Record<CreationMode, string> = {
  image: "图片生成", video: "视频生成", music: "音乐生成", audio: "SeedAudio 文本朗读",
  audio_omni: "SeedAudio 全能配音", avatar: "数字人", action: "动作模仿",
};

export const MODE_COSTS: Record<CreationMode, string> = {
  image: "首轮实测 11 积分 / 张；当前制作规则禁用即梦出图，只可离线构造。",
  video: "首轮 5 秒 480P 实测 60 积分；时长和账户配置会影响报价。",
  music: "首轮 300 秒 WAV 实测 6 积分；以当次回执为准。",
  audio: "纯文本朗读实测 12 积分 / 次。",
  audio_omni: "全能配音纯文本实测 12 积分 / 次；素材参考未实测。",
  avatar: "首轮 10 积分，Python 串联复测 12 积分；按音频秒数与当次报价。",
  action: "网页报价 32，实测回执 credits_consume=0；不能据此认定永久免费。",
};

const RATIOS = ["1:1", "3:4", "16:9", "4:3", "9:16", "2:3", "3:2", "21:9"];
const IMAGE_JSON = JSON.stringify({ image_uri: "tos-example/replace-with-real-uri", width: 1440, height: 2560 }, null, 2);
const AUDIO_JSON = JSON.stringify({ vid: "v_replace_with_real_vid", duration_ms: 4560 }, null, 2);

export const MODE_FIELDS: Record<CreationMode, ModeField[]> = {
  image: [
    { key: "text", label: "画面提示词", kind: "textarea", value: "一只坐在窗边的橘猫，柔和晨光，写实摄影" },
    { key: "ratio", label: "比例", kind: "select", value: "9:16", choices: RATIOS },
    { key: "resolution", label: "分辨率", kind: "select", value: "2k", choices: ["1k", "2k", "4k"] },
    { key: "quality", label: "细节", kind: "select", value: "medium", choices: ["low", "medium", "high"] },
    { key: "count", label: "张数（1–4）", kind: "number", value: "1" },
    { key: "negative_prompt", label: "排除内容（可选）", kind: "text", value: "" },
    { key: "seed", label: "Seed（可选整数）", kind: "number", value: "" },
  ],
  video: [
    { key: "text", label: "视频提示词", kind: "textarea", value: "成年男子向镜头自然挥手，固定镜头，人物动作清晰" },
    { key: "duration_s", label: "时长（4–30 秒）", kind: "number", value: "5" },
    { key: "ratio", label: "比例", kind: "select", value: "9:16", choices: ["9:16", "16:9", "1:1", "4:3", "3:4"] },
    { key: "seed", label: "Seed（可选整数）", kind: "number", value: "" },
  ],
  music: [
    { key: "text", label: "音乐描述", kind: "textarea", value: "温暖清晨的纯音乐，舒缓钢琴与弦乐，无人声" },
    { key: "duration_s", label: "时长（30–360 秒）", kind: "number", value: "300" },
    { key: "tags", label: "风格标签（逗号分隔）", kind: "tags", value: "温暖,纯音乐,钢琴" },
  ],
  audio: [
    { key: "text", label: "朗读文本", kind: "textarea", value: "你好，这是文本朗读测试。" },
    { key: "voice_id", label: "音色 ID", kind: "text", value: "", help: "从当前服务返回的模型音色目录选择。" },
  ],
  audio_omni: [
    { key: "text", label: "配音编排", kind: "textarea", value: "温柔男声轻声说：晚安。无背景音乐。", help: "纯文本已实测。结构化 unified_input 请切换到下方 JSON。" },
    { key: "unified_input", label: "unified_input JSON（可选）", kind: "json", value: "", placeholder: "留空则使用上方纯文本；填写后会忽略上方文本以外的输入。" },
  ],
  avatar: [
    { key: "image", label: "即梦图片素材 JSON", kind: "json", value: IMAGE_JSON },
    { key: "audio", label: "即梦音频素材 JSON", kind: "json", value: AUDIO_JSON },
    { key: "text", label: "动作描述", kind: "text", value: "自然说话，轻微点头" },
    { key: "seed", label: "Seed（可选整数）", kind: "number", value: "" },
  ],
  action: [
    { key: "image", label: "即梦图片素材 JSON", kind: "json", value: IMAGE_JSON },
    { key: "template_id", label: "模板 ID（留空用已实测模板）", kind: "text", value: "" },
    { key: "duration_s", label: "模板准确时长", kind: "number", value: "8" },
    { key: "seed", label: "Seed（可选整数）", kind: "number", value: "" },
  ],
};

export function initialOptions(mode: CreationMode): Record<string, string> {
  return Object.fromEntries(MODE_FIELDS[mode].map(field => [field.key, field.value]));
}

export function normalizeOptions(mode: CreationMode, values: Record<string, string>): Record<string, unknown> {
  const options: Record<string, unknown> = {};
  for (const field of MODE_FIELDS[mode]) {
    const raw = (values[field.key] ?? "").trim();
    if (!raw) continue;
    if (field.kind === "number") options[field.key] = Number(raw);
    else if (field.kind === "json") options[field.key] = JSON.parse(raw) as unknown;
    else if (field.kind === "tags") options[field.key] = raw.split(/[,，]/).map(item => item.trim()).filter(Boolean);
    else options[field.key] = raw;
  }
  if (mode === "audio_omni" && options.unified_input !== undefined) delete options.text;
  return options;
}

export const CREATION_MODES = [
  { mode: "image", label: "生成图片", icon: "▧" },
  { mode: "video", label: "生成视频", icon: "▷" },
  { mode: "audio", label: "生成配音", icon: "♫" },
  { mode: "music", label: "生成音乐", icon: "♬" },
] as const;

export function creationMode(params: URLSearchParams): typeof CREATION_MODES[number]["mode"] {
  return CREATION_MODES.find(item => item.mode === params.get("mode"))?.mode ?? "image";
}
