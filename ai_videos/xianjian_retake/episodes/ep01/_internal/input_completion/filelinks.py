from code import edit,ui
edit('tools/scene_assets.py',('raise ValueError(f"{name} 工程已变更")','raise ValueError(f"{name} 工程已变更")\n    return info'))
edit(ui.parents[1]/'api/routes/video_review__route.py',('    previews = {}','    previews = {}\n    projects = {}'),('        scene_assets.validate_dual_files(review.ROOT,table[pair.unityProject.id],pair)', '''        blender = table[pair.blenderProject.id]
        unity = table[pair.unityProject.id]
        meta = scene_assets.validate_dual_files(review.ROOT, unity, pair)
        archive = (review.ROOT / unity.path).with_name("unity.zip").relative_to(review.ROOT)
        projects = dict(blender=dict(path=blender.path, sha256=blender.sha256),
                        unity=dict(path=archive.as_posix(), sha256=meta["archive"]), scene=meta["scene"])'''),('shots=shots, previews=previews)','shots=shots, previews=previews, projects=projects)'))
edit(ui/'components/ProductionCards.tsx',('type EnvironmentInfo = {','''type EnvironmentInfo = {
  card:string;
  projects?:{blender:{path:string;sha256:string};unity:{path:string;sha256:string};scene:string};'''),('    {mode==="滑动对照"?<>','''    {env.projects?.unity && env.projects.blender && <div className="er-projects">
      {(["blender","unity"] as const).map(key=>{
        const file=env.projects![key];
        return <a key={key} download={env.card+(key==="unity"?"-unity.zip":".blend")}
          href={"/api/media?path="+encodeURIComponent(file.path)+"&v="+file.sha256}>
          {key==="unity"?"下载 Unity 工程 · ZIP":"下载 Blender 工程 · .blend"}</a>;
      })}
      <small>Unity 工程解压后用 Unity Hub 打开，再双击 {env.projects.scene}</small>
    </div>}
    {mode==="滑动对照"?<>'''))
with (ui/'components/EnvironmentReview.css').open('a',encoding='utf8') as f:f.write('''
.er-projects {display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin:12px 0;overflow-wrap:anywhere}
.er-projects a {color:inherit;text-decoration:underline;text-underline-offset:3px;font-weight:600}
''')
