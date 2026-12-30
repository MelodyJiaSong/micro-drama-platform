type Coords = Record<string, [string, number, number, number]>;

// Coordinates come from the selected instance's verified layout, in metres.
export function innWellCaption(coords: Coords): string {
  const door = coords["门石"]?.[1], well = coords["井心"]?.[1];
  if (!Number.isFinite(door) || !Number.isFinite(well)) return "站在院里朝向正门，按本版布局的门石和井心核对方位。";
  const dx = well - door;
  if (Math.abs(dx) < .005) return "本版井心与门石中轴对齐。";
  return `站在院里朝向正门，本版井在${dx > 0 ? "右" : "左"}手，井心在门石中轴以${dx > 0 ? "东" : "西"} ${Math.abs(dx).toFixed(2)} 米。`;
}

// The asset API includes survey files only when the survey matches the current .blend hash.
const surveyAngles: Record<string, string> = {
  "正向": "同版工程 · 正向", "反向": "同版工程 · 反向", "侧向": "同版工程 · 侧向",
  "广角空间总览": "同版工程 · 广角", "俯视布局": "同版工程 · 俯视剖切"
};

export function innSurveyPair(label: string, files: Record<string, {fileState: string}>) {
  const item = Object.entries(surveyAngles).find(([photo, survey]) => photo === label || survey === label);
  if (!item || item.some(name => files[name]?.fileState !== "ready")) return;
  const [photo, survey] = item;
  return label === photo ? {key: survey, title: "查看同向勘景图"} : {key: photo, title: "查看定装图"};
}
