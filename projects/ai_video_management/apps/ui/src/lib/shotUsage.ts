import type { CutShot, SceneSheet, Take } from "./sceneShots";

export const seconds = (value: number) => (Math.round((value + 1e-9) * 100) / 100).toFixed(2) + " 秒";
export const generationTime = (take: Take) => take.generatedSeconds + " 秒";
const numbers = new Intl.NumberFormat("zh-CN");
export const creditText = (credits?: number) => credits === undefined ? "积分未记录" : numbers.format(credits) + " 积分";

type TakeMap = SceneSheet["takes"];

function distinct(takes: Take[]) {
  return [...new Map(takes.map(t => [t.submit, t])).values()];
}

// The older scene receipts have local timestamps, while later retakes carry
// an explicit offset. Order the source videos independently of their cut order.
export function recordedAt(take: Take) {
  const value = take.recorded;
  return Date.parse(/^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?$/.test(value) ? value + "+08:00" : value) || 0;
}

export type OriginalShot = Pick<CutShot,"id"|"used"|"other"> & { submittedSources?:string[] };

export function originalTakes(shot: OriginalShot, takes: TakeMap, pinned?:string) {
  const used = new Set(shot.used.map(k => takes[k].submit));
  const candidates = distinct([...shot.other,...shot.used].map(k => takes[k]))
    .sort((a,b) => recordedAt(a) - recordedAt(b) || a.submit.localeCompare(b.submit,"en"));
  // A generation belongs to a shot only when this was its sole target. Neither
  // membership in a production group nor use in an edit transfers a debit.
  const own = candidates.filter(t=>t.singleShot===shot.id);
  const billed = own.filter(t=>t.credits !== undefined && t.credits>0);
  const adopted = (t:Take) => used.has(t.submit);
  const external = candidates.filter(t=>adopted(t) && !billed.includes(t));
  // An inserted original still has a real receipt. Project that receipt on
  // every shot using it, without assigning a new charge to any of the shots.
  // If there is no edit, only a submission plan naming the shot can establish
  // its source. Generic group membership and nearby footage are insufficient.
  const sources = !used.size && !billed.length
    ? candidates.filter(t=>shot.submittedSources?.includes(t.id) && t.credits!==0) : external;
  const sourceOnly = !billed.length && sources.length>0;
  const sourceBills = sources.filter(t=>t.credits !== undefined && t.credits>0);
  const first = billed.find(adopted) ?? billed.at(-1) ?? external[0] ?? sources.at(-1) ?? own.at(-1) ?? candidates.at(-1);
  const all = distinct([...billed,...sources, ...candidates.filter(t=>t===first || t.id===pinned || own.includes(t))]);
  const unused = billed.filter(t=>!adopted(t) && !(t.inFilm ?? t.usedIn.length>0));
  return { all, billed, external, used, first, sourceOnly, sourceBills, sources,
    sourceCredits:creditsOf(sources), missing:own.some(t=>t.credits===undefined),
    credits:creditsOf(billed), unusedCredits:creditsOf(unused) };
}

export function versionName(t:Take, originals: ReturnType<typeof originalTakes>) {
  const index = originals.billed.findIndex(item=>item.submit===t.submit);
  if (index>=0) return "第 "+(index+1)+" 次";
  const source = originals.external.indexOf(t);
  if (source>=0) return "剪入原片" + (originals.external.length>1 ? " "+(source+1) : "");
  const input=originals.sources.indexOf(t);
  return input>=0 && originals.sources.length>1 ? "原片 "+(input+1) : "原始素材";
}

// Rates differ even within one scene. A missing receipt must never become a
// zero charge, a guessed per-second price or a partial total.
export function creditsOf(takes: Take[]) {
  let sum = 0;
  for (const take of takes) {
    if (take.credits === undefined) return undefined;
    sum += take.credits;
  }
  return sum;
}

export function sceneUsage(data: {shots:OriginalShot[]; takes:TakeMap}) {
  const shots = data.shots;
  const all = distinct(Object.values(data.takes));
  const used = distinct(shots.flatMap(shot => shot.used.map(k => data.takes[k])));
  const ids = new Set(used.map(t => t.submit));
  return { total: all.length, used: used.length, single: all.filter(t => t.singleShot).length,
    generatedSeconds: all.reduce((n,t) => n + t.generatedSeconds, 0),
    credits: creditsOf(all), usedCredits: creditsOf(used),
    unusedCredits: creditsOf(all.filter(t => !ids.has(t.submit) && !t.inFilm)) };
}

function retainedFrames(shot: CutShot, takes: TakeMap, take: Take) {
  return shot.spans.reduce((n,s) =>
    !s.layer && takes[s.take].submit === take.submit ? n + s.end - s.at : n, 0);
}

export function takeUsage(data: SceneSheet, take: Take, fps: number) {
  const cuts = data.shots.map(shot => ({ id:shot.id, frames:retainedFrames(shot,data.takes,take) }))
    .filter(c => c.frames > 0);
  return { cuts, after:cuts.reduce((n,c) => n + c.frames, 0) / fps };
}

export function shotUsage(shot: CutShot, takes: TakeMap, fps: number) {
  const all = distinct([...shot.used,...shot.other].map(k => takes[k]));
  const single = all.filter(t => t.singleShot === shot.id);
  const grouped = all.filter(t => !t.singleShot);
  const borrowed = all.filter(t => t.singleShot && t.singleShot !== shot.id);
  const groups = new Map<string, number>();
  for (const t of grouped) {
    const code = /^g\d+$/.test(t.code) ? t.code.toUpperCase() : t.code;
    groups.set(code,(groups.get(code) ?? 0) + 1);
  }
  const groupSummary = [...groups].sort(([a],[b]) => a.localeCompare(b, "en", {numeric:true}))
    .map(([code,n]) => code + " " + n + " 个").join("、");

  // Use each submitted length exactly once. Source timestamps are measured
  // after choosing the in/out points and are not the original duration.
  const used = distinct(shot.used.map(k => takes[k]));
  const parts = used.map(t => {
    const frames = retainedFrames(shot,takes,t);
    const ranges = shot.spans.filter(s => takes[s.take].submit === t.submit)
      .map(s => ({ start:s.time, end:Math.min(s.sourceEnd,t.generatedSeconds), layer:s.layer }));
    const original = ranges.reduce((n,r) => r.layer ? n : n + r.end - r.start, 0);
    return { take:t, ranges, after:frames / fps, layer:frames === 0,
      retimed:Math.abs(original * fps - frames) > 1 + 1e-6 };
  });
  const before = parts.filter(p => !p.layer).map(p => p.take);
  const after = (shot.end - shot.start) / fps;
  return { single:single.length, grouped:grouped.length, borrowed:borrowed.length,
    singleCredits:creditsOf(single), groupedCredits:creditsOf(grouped),
    used:used.length, groupSummary, parts, before, after };
}
