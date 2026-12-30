from code import edit,ui
edit(ui/'components/ProductionCards.tsx',
 ('type StageProject={title:', 'type StageProject={span:number;coords:Record<string,[string,number,number,number]>;title:'),
 ('  const [key,select]=useState(env.instance);','''  const [params,setParams]=useSearchParams();
  const requested=params.get("instance");
  const key=requested && env.projects?.[requested]?requested:env.instance;'''),
 ('select(id);zoom("")','const q=new URLSearchParams(params);q.set("instance",id);setParams(q,{replace:true});zoom("")'),
 ('俯视图上北下南，部分视图隐藏遮挡物。','俯视图上北下南，图宽约 {project.span.toFixed(1)} 米。部分视图隐藏遮挡物。'),
 ('    <dialog className="er-zoom" ref={dialog}', '''    <details><summary>固定物与推定坐标 · 米</summary>
      <table><thead><tr><th>物件</th><th>Blender ID</th><th>X 东</th><th>Y 北</th><th>Z 高</th></tr></thead>
      <tbody>{Object.entries(project.coords).map(([label,[id,x,y,z]])=><tr key={label}><td>{label}</td><td>{id}</td><td>{x}</td><td>{y}</td><td>{z}</td></tr>)}</tbody></table>
    </details>
    <dialog className="er-zoom" ref={dialog}'''))
edit(ui/'components/SeedanceInputsPage.tsx',('cardHref("ai_videos/"+drama,env.deck,env.card)}','cardHref("ai_videos/"+drama,env.deck,env.card)+(env.instance?"&instance="+encodeURIComponent(env.instance):"")}'))
edit(ui/'components/AssetLibrary.tsx',('type Library = { environments?', 'type Library = { buildings?:Record<string,unknown>; environments?'),('new Set(homes.map(h=>h.instance)).size','Object.keys(data.buildings||{}).length'))
edit(ui.parents[1]/'api/routes/video_review__route.py',('        projects[state.instance]=dict(title=building.title,state=building.state,','''        layout=payload(state.layout)
        room=json.loads((review.ROOT/layout["path"]).read_bytes())[card]
        projects[state.instance]=dict(title=building.title,state=building.state,
            coords=room["anchors"],span=room["views"]["plan"]["span"],'''))

