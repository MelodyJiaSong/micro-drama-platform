from code import *
p=ui/'components/ProductionCards.tsx'
edit(p,('type StageProject={','type StageProject={survey?:{note:string;files:Record<string,SpaceFile>};'),('  const src=(file:SpaceFile)', '  const gallery={...project.survey?.files,...project.views};\n  const src=(file:SpaceFile)'),('    <div className="er-views">','''    {project.survey && <section aria-label="勘景对照">
      <h3>实机取材与建模对照</h3>
      <p>{project.survey.note}</p>
      <div className="er-views">{Object.entries({...project.survey.files,"本版广角":project.views["广角空间总览"]}).map(([name,file])=>
        <button key={name} className="er-proof" disabled={file.fileState!=="ready"} onClick={()=>{zoom(name==="本版广角"?"广角空间总览":name);dialog.current?.showModal()}}>
        {file.fileState==="ready" && <img src={src(file)} alt={name}/>}<b>{name}{file.fileState!=="ready"&&" · 失效"}</b></button>)}</div>
      <p>实机取材仅供比对。重复路线的停步点可能不同，局部陈设与尺寸仍待逐项验收。</p>
      <h3>本版原件与空间校核</h3>
    </section>}
    <div className="er-views">'''),('project.views[large] && <img src={src(project.views[large])}', 'gallery[large] && <img src={src(gallery[large])}'),('Object.keys(project.views).filter(n=>project.views[n]','Object.keys(gallery).filter(n=>gallery[n]'))
with (ui/'components/EnvironmentReview.css').open('a',encoding='utf8') as f:f.write("""
.engine-review .er-proof{border:1px solid var(--border);border-radius:8px;background:var(--bg-panel);color:inherit;overflow:hidden;cursor:zoom-in;text-align:left;padding:0}
.engine-review .er-proof img{display:block;width:100%;aspect-ratio:16/9;object-fit:contain;background:#171a1f}
.engine-review .er-proof b{display:block;padding:9px;font-size:13px}
.er-zoom footer{flex-wrap:wrap}
""")
p='projects/ai_video_management/apps/api/routes/video_review__route.py'
edit(p,('    for state in [env,*env.variants.values()]:','''    survey_path = owner / "_internal/environment_surveys.json"
    surveys = {}
    if survey_path.is_file():
        try:
            surveys = json.loads(survey_path.read_bytes())
        except (OSError, ValueError):
            surveys = {}
    for state in [env,*env.variants.values()]:'''),('    return dict(**env.model_dump','''        row = surveys.get(state.instance+"/"+card) if isinstance(surveys, dict) else None
        if isinstance(row, dict) and row.get("hash") == state.blender.sha256:
            from types import SimpleNamespace
            files = {}
            for ref in row.get("files", []):
                if not ref["path"].startswith(f"ai_videos/{drama}/") or ".." in ref["path"].split("/"):
                    continue
                files[ref["label"]] = dict(path=ref["path"],sha256=ref["sha256"],
                    fileState=_file_state(SimpleNamespace(path=ref["path"], sha256=ref["sha256"])))
            projects[state.instance]["survey"] = dict(note=row["note"], files=files)
    return dict(**env.model_dump'''))

