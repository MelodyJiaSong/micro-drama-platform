import { mediaUrl } from "../api";

export const GAME_CAPTURE_ROUTE = "/game-capture";
export const STATUS = {
  planned: "待采集", collecting: "采集中", review: "待审阅", retake: "需补采", approved: "已通过",
};
export const KINDS = { image: "图片", dialogue: "对白", video: "视频", audio: "音频" };
export const DECISIONS = { keep: "保留", retake: "补采", approve: "整场通过" };

export type Scene = { id: string; title: string; chapter?: string; place?: string };
export type Decision = keyof typeof DECISIONS;
export type Change = (action: Decision | "ingest", target: string, note?: string) => Promise<boolean>;
export type CaptureCheck = {
  id: string; label: string; kind: keyof typeof KINDS; hint: string; min_count: number;
  conditional: boolean; count: number; skip: string;
  covered: boolean;
  views: { subject: string; seen: string[]; missing: string[]; reason: string }[];
};
export type CaptureItem = {
  id: string; category: string; file: string; title: string; kind: keyof typeof KINDS; sha256: string;
  at_ms: number; end_ms?: number | null; note: string; source: string; issue: string; subject?: string; view?: string;
  speaker?: string; text?: string; replaces?: string; superseded?: boolean; decision?: Decision | ""; feedback?: string;
  focus?: [number, number, number, number] | null;
};
export type Capture = {
  review_after?: string;
  continuity?: Continuity | null; continuity_issue?: string;
  casting?: CastingIndex | null; casting_issue?: string;
  game: string; edition: string; scenes: Scene[]; scene: Scene; folder: string; status: keyof typeof STATUS;
  revision: string; start: string; stop: string; place: string; map_ref: string; checks: CaptureCheck[];
  items: CaptureItem[]; samples: CaptureItem[]; gaps: string[]; blocked: string[]; pending: boolean;
  next_batch: string; guide: string; prompt: string; scene_note: string;
  batches: { id: string; source: string; resume: string; limits: string; date: string }[];
  history: { target: string; action: Decision; note: string; date: string }[];
};

export type CastOption = { code: string; trait: string; note: string; sha256: string };
export type CastRole = { name: string; subject: string; character: string; caption: string; options: CastOption[] };
export type CastingIndex = {
  folder: string; characters: string; edition: string; download: string;
  originals: Record<string, string>; roles: CastRole[];
};

export interface Continuity {
  batch: string;
  actions: Record<string, { note: string; moments: { frame: number; at_ms: number; label: string; file: string; sha256: string }[] }>;
  adaptation?: { episode: string; scene: string; preview: string; links: Record<string, string[]> } | null;
}

export function trialLinks(drama: string, continuity: Continuity | null | undefined) {
  const trial = continuity?.adaptation;
  if (!trial) return null;
  const path = drama + "/episodes/" + trial.episode;
  const play = "/episode-preview?" + new URLSearchParams({ path: path + "/previews/" + trial.preview, audio: "1", screen: "1" });
  const target = trial.scene === "s1" ? "" : "&" + new URLSearchParams({ scene: trial.scene });
  return {
    play: play + target,
    board: "/storyboard-preview?" + new URLSearchParams({ path }) + target,
    dry: "/episode-preview?" + new URLSearchParams({ path, audio: "1" }) + target,
    shot: (shot: string) => play + "&" + new URLSearchParams({ scene: trial.scene, shot }),
  };
}

const endpoint = "/api" + GAME_CAPTURE_ROUTE;
export type CaptureView = "items" | "examples" | "past" | "retakes" | "casting";
export type CaptureFilter = { view: CaptureView; category: string; who: string };

export function activeFilter(params: URLSearchParams, data: Capture): CaptureFilter {
  const requested = params.get("view");
  if (requested === "casting" && data.casting) {
    const who = data.casting.roles.find(r => r.character === params.get("who"))?.character || "";
    return { view: "casting", who, category: "" };
  }
  const view = requested === "past" || requested === "retakes" || requested === "examples" ? requested :
    !requested && !params.has("category") && !params.has("item") &&
    data.samples.length && !data.items.some(i => !i.superseded) ? "examples" : "items";
  return { view, category: params.get("category") || "", who: params.get("who") || "" };
}

export function capturePerson(item: CaptureItem): string {
  return (item.kind === "dialogue" ? item.speaker : item.subject) || "";
}

export function surfaceItems(data: Capture, view: CaptureView): CaptureItem[] {
  if (view === "casting") return [];
  if (view === "examples") return data.samples;
  if (view === "past") return data.items.filter(i => i.superseded);
  return data.items.filter(i => !i.superseded && (view === "items" || i.issue || i.decision === "retake"));
}

export async function fetchCasting(drama: string, scene: string): Promise<{ scene: Scene; casting: CastingIndex }> {
  const response = await fetch(endpoint + "/casting?" + new URLSearchParams({ drama, scene }), { cache: "no-store" });
  const payload = await response.json().catch(() => null);
  if (!response.ok || !payload?.casting || payload.scene?.id !== scene) {
    throw Error(payload?.detail?.message || "暂时无法读取选角照。");
  }
  return payload;
}

export async function fetchCapture(drama: string, scene: string | null, change?: {
  action: Decision | "ingest"; target: string; revision: string; note: string;
}): Promise<Capture> {
  const query = new URLSearchParams({ drama });
  if (scene !== null) query.set("scene", scene);
  const response = await fetch(change ? endpoint : endpoint + "?" + query, change ? {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ drama, scene, ...change }),
  } : { cache: "no-store" });
  const payload = await response.json();
  if (!response.ok) throw new Error(payload?.detail?.message || `无法读取或保存本场资料（${response.status}）`);
  return payload as Capture;
}

export function sourceUrl(data: Capture, item: CaptureItem): string {
  return mediaUrl(data.folder + "/" + item.file, Number.parseInt(item.sha256.slice(0, 12), 16));
}

export function clockTime(ms: number): string {
  const pad = (n: number, length = 2): string => String(Math.floor(n)).padStart(length, "0");
  const h = ms >= 3600000 ? pad(ms / 3600000) + ":" : "";
  return h + pad(ms / 60000 % 60) + ":" + pad(ms / 1000 % 60) + "." + pad(ms % 1000, 3);
}

export function handoff(data: Capture, drama: string): string {
  const { scene, batches, items, checks } = data;
  const latest = batches.at(-1);
  const lines = [
    `本轮仅处理 ${scene.id}「${scene.title}」 · ${data.game} ${data.edition} · ${STATUS[data.status]}`,
    [scene.chapter, data.place].filter(Boolean).join(" / "),
    `${window.location.origin}${GAME_CAPTURE_ROUTE}?drama=${drama}&scene=${scene.id}`,
    `起点　${data.start}`, `停点　${data.stop}`,
    data.status === "approved" ? "本场已通过。请停下，不要开始新采集。" :
      data.status === "review" && !data.pending
        ? `${latest?.id || "本批"} 已入库，等待用户审阅。没有明确补采意见就停在这里，不重玩、不建新批次、不进入下一场。`
        : `本轮目录　${data.folder}/${data.next_batch}/`,
    data.status === "retake" && "只补用户提出或校验异常的内容。保留现用原件，不重做无关素材。",
    data.pending && data.status !== "approved" && "已发现本批清单，先核对原文件和入库状态，不要覆盖或重复采集。",
    latest && `上次停点　${latest.resume}`,
    latest?.limits && `已知局限　${latest.limits}`,
    data.scene_note && `整场意见　${data.scene_note}`,
    ...items.filter(i => !i.superseded && (i.decision === "retake" || i.issue))
      .map(i => `需补采　${i.id} ${i.title} · ${[i.issue, i.feedback].filter(Boolean).join("，")}。替换时填 replaces。`),
    ...checks.flatMap(c => [
      `- ${c.id} ${c.label}（${KINDS[c.kind]} · ${c.skip || `已收 ${c.count} 件${c.min_count > 1 ? "，至少 " + c.min_count + " 件" : ""}${c.conditional ? "，未发生可说明" : ""}`}）${c.hint}`,
      ...c.views.filter(v => v.missing.length).map(v =>
        `  ${v.subject} 缺${v.missing.join("、")}。${v.reason || "实机看不到的在 view_limits 逐人写明原因。"}`),
    ]),
  ];
  return lines.filter(Boolean).join("\n") + "\n\n" + data.prompt.trim();
}
