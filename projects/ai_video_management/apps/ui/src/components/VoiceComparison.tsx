import { useEffect, useRef, useState } from "react";
import { mediaUrl } from "../api";
import type { VoiceTest } from "../lib/continuity";

/** Use the same player for every sample. Changing take always restarts the sentence. */
export function VoiceComparison({ test }: { test: VoiceTest }) {
  const initial = Math.max(0, test.takes.findIndex(v => v.code === test.chosen));
  const [selected, setSelected] = useState(initial);
  const [paired, setPaired] = useState(false);
  const [continuous, setContinuous] = useState(false);
  const [reveal, setReveal] = useState(false);
  const [error, setError] = useState("");
  const player = useRef<HTMLAudioElement>(null);
  const serial = useRef(0);
  useEffect(() => {
    const audio = player.current;
    if (audio) audio.src = mediaUrl(test.takes[initial].path);
    setSelected(initial);
    setPaired(false);
    setContinuous(false);
  }, [initial, test.takes[initial].path]);
  const all = [...test.takes, test.baseline];
  const take = all[selected];
  const storage = "aivm.favorite." + test.takes[0].path;
  const [pick, setPick] = useState(() => {
    try { return sessionStorage.getItem(storage) ?? ""; } catch { return ""; }
  });
  function favorite() {
    const value = pick === take.code ? "" : take.code;
    setPick(value);
    try { sessionStorage.setItem(storage, value); } catch { /* optional, stays in memory */ }
  }
  function start(index: number, sequence = false, pair = paired, play = true) {
    const audio = player.current;
    if (!audio) return;
    const current = ++serial.current;
    setError("");
    setContinuous(sequence);
    setSelected(index);
    setPaired(pair);
    const clip = all[index];
    audio.src = mediaUrl(pair ? clip.paired : clip.path);
    if (play) void audio.play().catch(e => {
      if (current === serial.current && e?.name !== "AbortError") {
        setContinuous(false);
        setError("请按播放器的播放键继续。");
      }
    });
  }
  return <section className="pc-compare" aria-label="声音比选">
    <header><strong>声音比选</strong>
      <label><input type="checkbox" checked={paired} onChange={e =>
        start(selected, continuous, e.target.checked, player.current?.paused === false)} /> 接李逍遥的回应</label>
    </header>
    <p>{test.line}</p>
    {paired && <p><small>李逍遥　{test.reply}</small></p>}
    <div className="pc-versions">
      {all.map((v, index) => <button type="button" key={v.code} aria-pressed={index === selected}
        aria-label={v === test.baseline ? "原声" : v.code} onClick={() => start(index)}>
        {v === test.baseline ? "原声" : v.code}{pick === v.code ? " ★" : ""}
        <small>{test.chosen === v.code ? "试剪在用" : v.duration.toFixed(1) + " 秒"}</small>
      </button>)}
    </div>
    <div className="pc-listen">
      <button type="button" onClick={() => {
        if (continuous) { player.current?.pause(); setContinuous(false); }
        else start(0, true);
      }}>{continuous ? "停止连听" : "连听 " + test.takes.length + " 版"}</button>
      <audio ref={player} controls preload="metadata" aria-label="试音播放器"
        onEnded={() => {
          if (continuous && selected + 1 < test.takes.length) start(selected + 1, true);
          else setContinuous(false);
        }} />
    </div>
    <footer>
      <span aria-live="polite">{take === test.baseline ? "Seedance 试镜原声" : take.code + (reveal ? " · " + take.label : " · 即梦试音")}</span>
      <button type="button" onClick={() => setReveal(!reveal)}>{reveal ? "隐藏音色名" : "显示音色名"}</button>
      <button type="button" onClick={favorite} aria-pressed={pick === take.code}
        title="仅记在本标签页，不会替换试剪">{pick === take.code ? "★ 本页首选" : "☆ 标为首选"}</button>
    </footer>
    {error && <p role="status">{error}</p>}
  </section>;
}
