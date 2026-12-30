from code import edit,ui
c=ui/'components'
edit(c/'SeedanceInputsPage.tsx',('import { SceneShots }','import { useFileChanges } from "../lib/fileEvents";\nimport { SceneShots }'),('type Plan = {','type Plan = { requested?:string; numbering?:string;'),('  const [failure, setFailure] = useState("");','''  const [failure, setFailure] = useState("");
  const [revision, refresh] = useState(0);
  const [show,folder,sceneId]=scene.split("/");
  const root=show && folder ? "ai_videos/"+show+"/episodes/"+folder : null;
  useFileChanges(root,paths=>{
    if (paths.some(p=>p==="*" || p===root+"/_internal/scene_assets.json" ||
      p===root+"/_internal/scene_shots/local/"+sceneId+".json" ||
      p===root+"/_internal/scene_reviews/"+sceneId+"/shot_inputs.json" ||
      p.startsWith(root+"/previews/local_"+sceneId+"/"))) refresh(n=>n+1);
  });'''),('setPlan(data);','setPlan({...data,requested:scene});'),('  }, [scene]);','  }, [scene,revision]);'),('if (plan?.scene && scene!==plan.scene)','if (plan?.scene && plan.requested===scene && scene!==plan.scene)'),('[scene, plan?.scene, setParams]', '[scene, plan?.scene, plan?.requested, setParams]'),('const local=/^','const local=plan.numbering==="local-v1" && /^'),('    <header><h2><b>{row.shot}</b>　{row.title}</h2>', '    <header><h2><b>{row.shot}</b>　{row.title}</h2>'))
edit('projects/ai_video_management/apps/api/routes/video_review__route.py',('    import json\n    from tools import scene_assets','    from tools import scene_assets'),("    aliases = {}","    numbered = set()\n    aliases = {}"),('            indexed[name] = (episode,key)','            if doc.numbering:\n                numbered.add(name)\n            indexed[name] = (episode,key)'),('        if selected in indexed:', '        if selected in numbered:\n            result["numbering"] = "local-v1"\n        if selected in indexed:'))
edit(c/'SceneShots.tsx',('      <button onClick={() => jumpToSection(".ss-shots")}>镜头列表</button>', '''      <button onClick={() => jumpToSection(".ss-shots")}>镜头列表</button>
      {inputs && <select aria-label="定位镜头" value={focus?.id ?? ""} onChange={e=>locate(e.target.value)}>
        <option value="" disabled>跳到镜头</option>
        {data.shots.map(s=><option key={s.id} value={s.id}>{s.id.toUpperCase()} · {s.title}</option>)}
      </select>}'''),('<ShotState identity=', '<ShotState key={[...s.used,...s.other].join("/")} identity='))
with (c/'SceneShots.css').open('a',encoding='utf8') as f:f.write('''
.ss-unified .ss-shortcuts select {min-width:0;max-width:42%;padding:6px;border:1px solid var(--line);border-radius:6px}
@media(max-width:540px){.ss-unified .ss-shortcuts{gap:4px}.ss-unified .ss-shortcuts select{max-width:34%}}
''')

