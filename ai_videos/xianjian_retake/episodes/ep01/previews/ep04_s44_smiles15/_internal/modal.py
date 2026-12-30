from pathlib import Path
p=Path('projects/ai_video_management/apps/ui/src/components/SeedanceInputsPage.tsx')
s=p.read_text('utf-8-sig').replace('useEffect, useState','useEffect, useRef, useState')
s=s[:s.index('function Original')]+'''function mediaUrl(file: Asset) {
  return "/api/media?path=" + encodeURIComponent(file.path) + "&v=" + file.sha256;
}

function Preview({ row, start, close }: { row: Shot; start: number; close: () => void }) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [at, setAt] = useState(start);
  const size = row.inputs.length;
  const file = row.inputs[at];
  const url = mediaUrl(file);
  const step = (delta: number) => setAt(i => (i + delta + size) % size);
  useEffect(() => {
    const el = dialog.current!;
    el.showModal();
    return () => el.close();
  }, []);
  return <dialog className="seed-preview" ref={dialog} aria-label="原件预览"
    onCancel={close} onClick={e => { if (e.target === e.currentTarget) close(); }}
    onKeyDown={e => {
      if (e.target instanceof HTMLMediaElement) return;
      if (e.key === "ArrowRight") step(1);
      if (e.key === "ArrowLeft") step(-1);
    }}>
    <div className="seed-viewer">
      <header><strong>{row.shot}　{file.tag}　{file.role}</strong>
        <button type="button" onClick={close} aria-label="关闭预览">关闭 ×</button></header>
      <div className="seed-stage" key={url}>
        {file.kind === "image" ? <img src={url} alt={file.role} /> :
          file.kind === "video" ? <video controls autoPlay playsInline src={url} /> :
          <audio controls autoPlay src={url} />}
      </div>
      <footer>
        <button type="button" disabled={size === 1} onClick={() => step(-1)}>← 上一份</button>
        <span aria-live="polite">{at + 1} / {size}　{file.name}</span>
        <button type="button" disabled={size === 1} onClick={() => step(1)}>下一份 →</button>
      </footer>
    </div>
  </dialog>;
}

function Original({ file, open }: { file: Asset; open: () => void }) {
  const url = mediaUrl(file);
  return <figure data-purpose={file.purpose}>
    <figcaption><b>{file.tag}</b> {file.role}</figcaption>
    <button className="seed-open" type="button" aria-label={"预览 " + file.tag} onClick={open}>
      {file.kind === "image" ? <img src={url} alt={file.role} /> :
        file.kind === "audio" ? <><audio preload="metadata" src={url} />▶　试听音频</> :
        <><video muted playsInline preload="metadata" src={url} />▶　预览视频</>}
    </button>
    <div className="seed-file-actions">
      <button type="button" onClick={open}>{file.name}</button>
      <a href={url} download={file.name} title={"SHA-256  " + file.sha256}>下载原件</a>
    </div>
  </figure>;
}

'''+s[s.index('function ShotSection'):]
s=s.replace('  const [copy, setCopy]', '  const [preview, setPreview] = useState<number | null>(null);\n  const [copy, setCopy]')
s=s.replace('row.inputs.map(file => <Original key={file.tag} file={file} />)}</div>', '''row.inputs.map((file, i) => <Original key={file.tag} file={file} open={() => setPreview(i)} />)}</div>
    {preview !== null && <Preview row={row} start={preview} close={() => setPreview(null)} />}''')
p.write_text(s,'utf8')
p=p.with_suffix('.css')
s=p.read_text('utf-8-sig')
p.write_text(s+"""
.seed-files .seed-open { padding:0; min-height:48px; overflow:hidden; border:0; color:var(--accent-strong); background:var(--bg-sidebar) }
.seed-open video { pointer-events:none }
.seed-file-actions,.seed-viewer footer { display:flex; justify-content:space-between; align-items:center; gap:10px }
.seed-file-actions button { font-size:12px; text-align:left; padding:2px 0; border:0; color:var(--accent); overflow-wrap:anywhere; min-width:0 }
.seed-file-actions a { flex:none }
.seed-preview { width:94vw; height:94dvh; max-width:none; max-height:none; border:0; padding:0; border-radius:14px; background:#101319; color:white }
.seed-preview::backdrop { background:#070b12cc }
.seed-viewer { display:grid; height:100%; grid-template-rows:auto minmax(0,1fr) auto }
.seed-viewer header,.seed-viewer footer { padding:12px 18px; background:#1c232f }
.seed-viewer header { flex-wrap:nowrap }
.seed-viewer button { background:#343f52; color:white; border-color:#66758b; flex:none }
.seed-viewer button:hover { background:#43546d }
.seed-viewer footer span { overflow:hidden; text-overflow:ellipsis; white-space:nowrap }
.seed-stage { display:grid; place-items:center; min-height:0; grid-template:100% / 100% }
.seed-stage img,.seed-stage video { width:100%; height:100%; object-fit:contain }
.seed-stage audio { width:min(90%,800px) }
body:has(.seed-preview[open]) .main-pane { overflow:hidden }
""",'utf8')
