from code import edit,ui
c=ui/'components'
p=c/'AssetLibrary.tsx'
s=p.read_text('utf8')
a=s.index('    <span>{data.assets.length}');b=s.index('</header>',a)
s=s[:a]+'''    <span>{category==="背景" && homes.length ? <>
      {homes.length} 个环境 · {homes.filter(h=>h.comparison).length} 组双引擎对比 · {homes.filter(h=>h.status==="current"&&!h.missing.length).length} 个验收完成</> :
      <>人物包 · {data.packages.length} 套登记 · {data.packages.filter(p=>p.status==="current"&&p.missing?.length===0).length} 套验收完成 · {data.packages.filter(p=>p.missing?.length).length} 套待验收</>}</span>'''+s[b:]
s=s.replace('environments?:Record<string,{deck:string;', 'environments?:Record<string,{comparison?:{blenderRender:{id:string};unityRender:{id:string}};deck:string;')
s=s.replace('  const homes=','  const byId=new Map(data.assets.map(a=>[a.id,a]));\n  const homes=')
s=s.replace('      <div className="asset-grid">{homes.map(h=><a key={h.card}', '''      <div className="er-catalog">{homes.map(h=><a key={h.card}''').replace('        {h.title} · {h.status','''        {h.comparison && <div>{[h.comparison.blenderRender,h.comparison.unityRender].map((link,i)=>{
          const a=byId.get(link.id);return a && <span key={a.id}><img loading="lazy" src={url(a)} alt=""/><b>{i===0?"Blender":"Unity"}</b></span>;
        })}</div>}
        {h.title} · {h.status''')
p.write_text(s,'utf8')
with (c/'AssetLibrary.css').open('a',encoding='utf8') as f:f.write('''
.er-catalog{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,390px),1fr));gap:18px;margin:18px 0 32px}
.er-catalog>a{display:block;border:1px solid var(--border);border-radius:12px;padding:10px;background:var(--bg-panel);color:var(--text);text-decoration:none}
.er-catalog>a:hover{border-color:var(--accent-strong)}
.er-catalog>a>div{display:grid;grid-template-columns:1fr 1fr;gap:3px;margin-bottom:10px}
.er-catalog span{position:relative}
.er-catalog img{display:block;aspect-ratio:16/9;width:100%;border-radius:4px}
.er-catalog b{position:absolute;left:5px;bottom:5px;color:#fff;background:#132329b8;padding:2px 6px;font-size:11px;border-radius:4px}
''')

