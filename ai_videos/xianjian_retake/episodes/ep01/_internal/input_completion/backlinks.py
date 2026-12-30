from code import edit,ui
edit('projects/ai_video_management/apps/api/routes/video_review__route.py',("@router.get('/api/seedance-inputs')",'''@router.get('/api/environment-home')
def environment_home(drama: str, card: str):
    from tools import scene_assets
    from tools.asset_registry import registry, verify_file

    owners = {f.parents[1].name:f.parents[1] for f in
              (review.ROOT / "ai_videos").glob("*/_internal/asset_registry.json")}
    if drama not in owners:
        return {}
    owner = owners[drama]
    reg = registry(owner)
    env = reg.environments.get(card)
    if not env:
        return {}
    table = {asset.id:asset for asset in reg.assets}
    verify_file(review.ROOT,table[env.master.id])
    shots = []
    for file in sorted(owner.glob("episodes/*/_internal/scene_assets.json")):
        doc = scene_assets.load(file.parents[1])
        for key,scene in doc.scenes.items():
            for shot in scene.shots:
                use = shot.environment
                if use and use.home == card:
                    shots.append(dict(scene=f"{drama}/{doc.episode}/{key}",shot=shot.id,title=shot.title,
                                      label=key.upper().replace("_"," ")+" "+shot.id.upper(),
                                      image=table[use.plate.id].path))
    return dict(**env.model_dump(exclude_none=True), missing=env.gaps(), shots=shots)


@router.get('/api/seedance-inputs')'''))
p=ui/'components/ProductionCards.tsx'
edit(p,('  materials:string[]; anchors:string[]; master:{version:string};','''  materials:string[]; anchors:string[]; master:{version:string};
  shots:{scene:string;shot:string;title:string;label:string;image:string}[];'''),('function EnvironmentStatus({drama,id}:{drama:string;id:string}) {','function useEnvironment(drama:string,id?:string) {'),('    const abort=new AbortController();','    if(!id) return;\n    const abort=new AbortController();'),('fetch("/api/asset-library?drama="+encodeURIComponent(drama.split("/").at(-1)!),','fetch("/api/environment-home?"+new URLSearchParams({drama:drama.split("/").at(-1)!,card:id}),'),('setEnv(data?.environments?.[id]);','setEnv(data?.master ? data : undefined);'),('  if (!env) return null;','  return env;\n}\n\nfunction EnvironmentStatus({env}:{env:EnvironmentInfo}) {'),('  const active = card.images[index];','  const env=useEnvironment(drama,book.groups.some(g=>g.kind==="background" && g.cards.includes(card))?card.id:undefined);\n  const active = card.images[index];'),('''{book.groups.some(g=>g.kind==="background" && g.cards.includes(card)) &&
          <EnvironmentStatus drama={drama} id={card.id}/>}''','{env && <EnvironmentStatus env={env}/>}'),('''      <h2>{card.shots.length ?''','''      {env ? <>
        <h2>关联镜头 · 当前主版 <small>{env.shots.length}</small></h2>
        <div className="pc-shots">{env.shots.map(s=><Link key={s.scene+s.shot}
          to={"/seedance-inputs?"+new URLSearchParams({scene:s.scene,shot:s.shot})}>
          <img loading="lazy" src={mediaUrl(s.image)} alt=""/>{s.label}　{s.title}</Link>)}</div>
      </> : <>
      <h2>{card.shots.length ?'''),('{s.scene.toUpperCase()}　{s.title}</Link>)}</div>', '{s.scene.toUpperCase()}　{s.title}</Link>)}</div>\n      </>}'))

