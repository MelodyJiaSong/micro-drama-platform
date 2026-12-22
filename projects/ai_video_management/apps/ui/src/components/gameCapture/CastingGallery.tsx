import { useEffect, useRef, useState } from "react";
import { mediaUrl } from "../../api";
import type { CastingIndex, CastOption, CastRole, Scene } from "../../lib/gameCapture";
import { Icon } from "./Icon";
import "./casting.css";

type Portrait = CastOption & { role: CastRole; url: string; original?: boolean };
type GalleryProps = {
  data: CastingIndex;
  scene: Scene;
  who: string;
  chooseRole: (character: string) => void;
  openSource: (name: string) => void;
};

function portraits(data: CastingIndex, role: CastRole): Portrait[] {
  const variants: Portrait[] = role.options.map(o => ({
    ...o, role, url: mediaUrl(data.folder + "/" + o.code + ".png", parseInt(o.sha256.slice(0, 12), 16)),
  }));
  const hash = data.originals[role.character];
  if (hash) variants.push({
    code: role.character, trait: "试片定妆", note: "第一场试片的造型，供对照。", role, sha256: hash, original: true,
    url: mediaUrl(data.characters + "/" + role.character + "/" + role.character + ".png", parseInt(hash.slice(0, 12), 16)),
  });
  return variants;
}

function restore(key: string, all: Portrait[]): string[] {
  try {
    const saved: unknown = JSON.parse(localStorage.getItem(key) ?? "[]");
    if (!Array.isArray(saved)) return [];
    return all.filter(o => !o.original && saved.includes(o.code + "/" + o.sha256)).map(o => o.code);
  } catch { return []; }
}

function CloserLook({ all, start, chosen, choose, close }: {
  all: Portrait[]; start: string[]; chosen: string[]; choose: (item: Portrait) => void; close: () => void;
}): JSX.Element {
  const modal = useRef<HTMLDialogElement>(null);
  const [codes, setCodes] = useState(start);
  const [active, setActive] = useState(0);
  useEffect(() => {
    const node = modal.current!;
    if (node.showModal) node.showModal(); else node.open = true;
    return () => node.close?.();
  }, []);
  const replace = (i: number, next: string) => {
    setActive(i);
    setCodes(current => current.map((code, index) => index === i ? next : code));
  };
  const turn = (i: number, delta: number) => {
    const item = all.find(x => x.code === codes[i])!;
    const same = all.filter(x => x.role.character === item.role.character);
    replace(i, same[(same.indexOf(item) + delta + same.length) % same.length].code);
  };
  const second = all.find(x => x.code !== codes[0] && !x.original &&
    x.role.character === all.find(item => item.code === codes[0])?.role.character) ?? all.find(x => x.code !== codes[0]);
  return <dialog ref={modal} className="cast-dialog" aria-label="试镜对照" onCancel={close}
    onClick={e => { if (e.target === modal.current) close(); }}
    onKeyDown={e => {
      if (e.target instanceof HTMLSelectElement) return;
      if (e.key === "ArrowLeft" || e.key === "ArrowRight") {
        e.preventDefault();
        turn(active, e.key === "ArrowLeft" ? -1 : 1);
      }
    }}>
    <div className="cast-lightbox">
      <div className="gc-row">
        <h2>{codes.length === 1 ? "试镜大图" : "并排对照"}</h2>
        <div className="gc-actions">
          {codes.length === 1 && second && <button className="gc-btn" onClick={() => setCodes([codes[0], second.code])}>
            <Icon name="panel" />加一张对照</button>}
          {codes.length > 1 && <button className="gc-btn" onClick={() => { setCodes([codes[active]]); setActive(0); }}>单张看</button>}
          <button aria-label="关闭大图" className="gc-btn gc-icon" onClick={close}><Icon name="close" /></button>
        </div>
      </div>
      <div className="cast-duo" data-count={codes.length}>
        {codes.map((code, index) => {
          const item = all.find(x => x.code === code)!;
          const selected = chosen.includes(code);
          return <section key={index} data-active={index === active} onFocus={() => setActive(index)} onClick={() => setActive(index)}>
            <div className="cast-switch">
              <button aria-label={item.role.name + " 上一张"} className="gc-btn gc-icon" onClick={() => turn(index, -1)}><Icon name="previous" /></button>
              <select aria-label={"对照图 " + (index + 1)} value={code} onChange={e => replace(index, e.target.value)}>
                {all.map(o => <option key={o.code} value={o.code}>{o.original ? "原版" : o.code} · {o.role.name} · {o.trait}</option>)}
              </select>
              <button aria-label={item.role.name + " 下一张"} className="gc-btn gc-icon" onClick={() => turn(index, 1)}><Icon name="next" /></button>
            </div>
            <img src={item.url} alt={item.role.name + " " + (item.original ? "试片版" : code) + " 大图"} />
            <div className="gc-row cast-details">
              <b>{item.original ? "试片版" : code} · {item.trait}</b>
              <a href={item.url} rel="noreferrer" target="_blank">原图 ↗</a>
              {!item.original && <button className="gc-btn gc-primary" aria-pressed={selected}
                onClick={() => choose(item)}>{selected ? "取消 " : "选择 "}{code}</button>}
            </div>
            <p>{item.note}</p>
          </section>;
        })}
      </div>
    </div>
  </dialog>;
}

export function CastingGallery({ data, scene, who, chooseRole, openSource }: GalleryProps): JSX.Element {
  const all = data.roles.flatMap(role => portraits(data, role));
  const storageKey = "casting:" + data.folder;
  const [codes, setCodes] = useState(() => restore(storageKey, all));
  const [dialog, setDialog] = useState<string[]>([]);
  const [copied, setCopied] = useState<"ok" | "failed" | "">("");
  const [saved, setSaved] = useState(true);
  const chosen = all.filter(x => codes.includes(x.code));
  const chosenText = chosen.map(x => x.role.name + " " + x.code).join(" ＋ ");
  const selection = scene.id + " " + scene.title + " · " + data.edition + " 试镜意向　" + chosenText;
  const choose = (candidate: Portrait): void => {
    const next = chosen.filter(x => x.role.character !== candidate.role.character);
    if (!codes.includes(candidate.code)) next.push(candidate);
    setCodes(next.map(x => x.code));
    setCopied("");
    try {
      localStorage.setItem(storageKey, JSON.stringify(next.map(x => x.code + "/" + x.sha256)));
      setSaved(true);
    } catch { setSaved(false); }
  };
  const copy = async () => {
    try { await navigator.clipboard.writeText(selection); setCopied("ok"); } catch { setCopied("failed"); }
  };
  const visibleRoles = data.roles.filter(role => !who || role.character === who);
  const total = visibleRoles.reduce((count, role) => count + role.options.length, 0);
  const focused = all.filter(x => !x.original && x.role.character === visibleRoles[0]?.character);
  const pair = visibleRoles.length === 1
    ? [...focused.filter(x => codes.includes(x.code)), ...focused.filter(x => !codes.includes(x.code))].slice(0, 2)
    : chosen.slice(0, 2);
  return <section className="gc-casting" aria-label="人物试镜">
    <div className="cast-heading gc-row">
      <div><h1>人物试镜</h1><span>{scene.title}　/　第 {data.edition.slice(1)} 轮 · {total} 张试镜照</span></div>
      <div className="gc-actions">
        {who && data.roles.length > 1 && <button className="gc-btn" onClick={() => chooseRole("")}>全部角色</button>}
        {data.download && <a download={data.download} className="gc-btn" href={mediaUrl(data.folder + "/" + data.download)}>下载原图包</a>}
      </div>
    </div>
    <div className="cast-picks gc-row">
      <span>{chosen.length ? <><b>我的选择</b>　{chosenText}</> : pair.length === 2 ? "点「并排看」切换两侧照片，选定后再点「选择」" : "每个角色选一张，点照片看大图"}</span>
      <div className="gc-actions">
        <button className="gc-btn" disabled={pair.length < 2} onClick={() => setDialog(pair.map(x => x.code))}>
          <Icon name="panel" />并排看</button>
        <button className="gc-btn gc-primary" disabled={!chosen.length} onClick={() => void copy()}>
          <Icon name={copied === "ok" ? "tick" : "copy"} />{copied === "ok" ? "已复制" : "复制选择"}</button>
      </div>
      {copied === "failed" && <input aria-label="选择文字" onFocus={e => e.target.select()} readOnly value={selection} />}
    </div>
    {visibleRoles.map(role =>
      <section className="cast-role" key={role.character} aria-label={role.name + " 候选"}>
        <div className="gc-row cast-role-header">
          <div><h2>{role.name}</h2><small>{role.caption}</small></div>
          <div className="gc-actions">
            {data.originals[role.character] && <button onClick={() => setDialog([role.character])}>试片定妆</button>}
            <button onClick={() => openSource(role.subject)}>实机人物</button>
          </div>
        </div>
        <div className="cast-grid">
          {all.filter(x => !x.original && x.role.character === role.character).map(item => {
            const active = codes.includes(item.code);
            return <article key={item.code} data-selected={active}>
              <button className="cast-img" aria-label={"查看 " + item.code + " 大图"} onClick={() => setDialog([item.code])}>
                <img src={item.url} alt={role.name + " " + item.code + " " + item.trait} />
                <span>{item.code}</span>
              </button>
              <button className="cast-choose" aria-label={"选择 " + item.code} aria-pressed={active} onClick={() => choose(item)}>
                <b>{item.trait}</b><span>{active && <Icon name="tick" size={14} />}{active ? "已选" : "选择"}</span>
              </button>
            </article>;
          })}
        </div>
      </section>)}
    <p className="cast-foot">{saved ? "选择保存在当前浏览器。" : "当前浏览器无法保存，离开前请复制。"}复制编号发给我后再换演员。试片和游戏原件保持不变。</p>
    {dialog.length > 0 && <CloserLook all={all} start={dialog} chosen={codes} choose={choose} close={() => setDialog([])} />}
  </section>;
}
