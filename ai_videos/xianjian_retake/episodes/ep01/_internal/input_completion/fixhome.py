from code import *
c=ui/'components'
edit('projects/ai_video_management/apps/api/routes/video_review__route.py',('''                    shots.append(dict(scene=f"{drama}/{doc.episode}/{key}",shot=shot.id,title=shot.title,''','''                    _, binding = scene.unit(shot.id)
                    instance = binding.instance if binding else ""
                    selected = env.select(instance)
                    plate = table.get(use.plate.id)
                    note = use.method
                    if not selected or not plate or _file_state(plate) != "ready":
                        note = "引用失效"
                    elif use.method != "直接" and (not use.source or use.source not in plate.sources):
                        note += " · 来源未绑定"
                    elif use.source and use.source != selected.master and use.source not in selected.views.values():
                        note += " · 来源待对照"
                    shots.append(dict(instance=instance, note=note,
                                      scene=f"{drama}/{doc.episode}/{key}",shot=shot.id,title=shot.title,'''),('image=table[use.plate.id].path','image=plate.path if note != "引用失效" else ""'))
edit(c/'ProductionCards.tsx',('shots:{scene:string;shot:string;title:string;label:string;image:string}', 'shots:{instance:string;note:string;scene:string;shot:string;title:string;label:string;image:string}'),('  const active = card.images[index];','''  const [locationParams]=useSearchParams();
  const related=env?.shots.filter(s=>s.instance===(locationParams.get("instance")||env.instance))||[];
  const active = card.images[index];'''),('关联镜头 · 当前主版 <small>{env.shots.length}','关联镜头 · 所选实例 <small>{related.length}'),('env.shots.map','related.map'),('<img loading="lazy" src={mediaUrl(s.image)} alt=""/>{s.label}', '{s.image&&<img loading="lazy" src={mediaUrl(s.image)} alt=""/>}<small>{s.note}</small>{s.label}'),('  const card = selected ?? group?.cards[0];','  const card = id ? selected : group?.cards[0];'))
edit(c/'AssetLibrary.tsx',('const owner=entries.find','const owners=entries.filter'),('{owner&&<a href={homeUrl(owner)}>所属环境 · {owner.title} ↗</a>}','''{owners.map(owner=><p key={owner.card+owner.instance}><a href={homeUrl(owner)}>所属环境 · {owner.title} · {data.buildings?.[owner.instance]?.state} ↗</a></p>)}'''),('const [preview,open]', 'const [term,setTerm]=useState("");\n  const [preview,open]'),('<div className="er-catalog">{entries.map', '''<input type="search" aria-label="筛选环境" placeholder="查地点、编号或状态" value={term} onChange={e=>setTerm(e.target.value)}/>
      <div className="er-catalog">{entries.filter(h=>[h.title,h.card,h.instance,data.buildings?.[h.instance]?.state,data.buildings?.[h.instance]?.title].join(" ").toLowerCase().includes(term.trim().toLowerCase())).map'''),('Record<string,{state:string}>','Record<string,{state:string;title:string}>'),('p.status==="pending" ? "缺少"+["三表情整卡",!pack.views&&"三视图",!pack.voice&&"声样",!pack.portrait&&"定妆照"].filter(Boolean).join("、")+"，仅供核对，禁止提交。"'.replace('p.status','pack.status'),'pack.status==="pending" ? "仅供核对，禁止提交。"'))

