from code import *
p=ui/'components/EnvironmentLibrary.tsx'
edit(p,('  const list=','  const instancePage=!!instance && !area;\n  const list='),('            <code>{i.id}', '''            {instancePage ? <>
            <code>{i.id}'''),('          </header>\n          <details>', '''            </> : <Link to={placeHref(drama,site.id,i.id)}>查看实例工程 →</Link>}
          </header>
          {instancePage && <details>'''),('</code></details>','</code></details>}'))
p=ui/'components/ProductionCards.tsx'
edit(p,('      {project.blender.fileState==="ready" && <a href={src(project.blender)} download={key+".blend"}>下载实例 Blender 工程</a>}\n',''),('{state.title}</Link> /','{state.title}（实例工程）</Link> /'))
p=ui/'components/AssetLibrary.tsx'
edit(p,('Record<string,{state:string;title:string}>','Record<string,{site:string;state:string;title:string}>'),('  const choices=data.assets.filter(a=>a.category===category','''  const isProject=(a:Item)=>a.category==="背景" && /\\.blend$/i.test(a.path);
  const library="/drama?"+new URLSearchParams({drama:"ai_videos/"+data.drama,deck:"library",kind:"background"});
  if(single && isProject(single)){
    const owner=entries.find(h=>h.blender.id===single.id);
    const site=owner&&data.buildings?.[owner.instance]?.site;
    return owner&&site ? <Navigate replace to={library+"&"+new URLSearchParams({site,instance:owner.instance})}/>
      : <p>该工程未绑定当前实例。<a href={library}>查看在用环境</a></p>;
  }
  const choices=data.assets.filter(a=>!isProject(a) && a.category===category'''),('const items=data.assets.filter(a=>a.subject','const items=data.assets.filter(a=>!isProject(a) && a.subject'),('single.fileState==="ready"&&single.path.endsWith(".blend")','single.category!=="背景"&&single.fileState==="ready"&&single.path.endsWith(".blend")'),('点击审看 Blender 工程与五向 Codex 高清图','点击审看机位与五向 Codex 高清图'))
edit('ai_videos/xianjian_retake/README.md',('每个实例独占一份完整地点 Blender 文件。','每个实例独占一份完整地点 Blender 文件。只有实例主页展示工程下载、布局文件和工程指纹。地点、区域、机位卡与旧版工程入口只链接到所属实例，停用工程不得出现在在用列表。'))

