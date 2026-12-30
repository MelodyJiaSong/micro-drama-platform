from code import edit,ui
lib=ui/'lib';c=ui/'components'
edit(lib/'sceneShots.ts',('export interface ShotIndex {','''export interface ShotIndex {
  numbering?: "local-v1";
  aliases?: Record<string,{part:string;scene:string;shots:Record<string,string>;variants?:Record<string,Record<string,string>>}>;'''),('const file = root + "/"','const file = index.numbering ? root + "/local/" + index.episode.split("/").at(-1) + "_" + scene + ".json" : root + "/"'),('  if (shot) query.set("shot", scene + "_" + shot);','''  if (shot) {
    const source=Object.entries(index.aliases?.[scene]?.shots ?? {}).find(([,id])=>id===shot)?.[0];
    query.set("shot", scene + "_" + (source ?? shot));
  }'''))
edit(lib/'seriesShots.ts',('manifest:{schema','manifest:{numbering?:string;schema'),('root+"/series/"+entry.part','root+(manifest.numbering==="local-v1"?"/local/":"/series/")+entry.part'),('  media:string; shot:string;', '  media:string; shot:string; sourceShot?:string; sourceScene?:string;'))
edit(c/'SeriesSources.tsx',('scene:board?segment.scene:data.id','scene:segment.sourceScene ?? (board?segment.scene:data.id)'),('shot:segment.shot','shot:segment.sourceShot ?? segment.shot'),('data, shot, take, originals, onChoose','data, shot, take, originals, onChoose, unified'),('  data:EditionSheet; shot:SeriesShot;', '  unified?:boolean; data:EditionSheet; shot:SeriesShot;'),('{shot.draft && <Draft','{!unified && shot.draft && <Draft'),('{players}<Draft shot={shot}/>','{players}{!unified && <Draft shot={shot}/>}'))
edit(lib/'continuity.ts',('shotScenes?: { id:', 'shotScenes?: { sourceScene?:string; id:'),('    folder.children!.push({type:"file", lifetime:"persistent", name:s.id','''    if (s.sourceScene) {
      const key=[node.path.split("/").at(-1),episode,part+"_"+s.id].join("/");
      folder.children!.push({type:"file",lifetime:"persistent",name:s.id.toUpperCase()+" · "+s.title,
        path:path+"/"+s.id,navigation_href:"/seedance-inputs?scene="+encodeURIComponent(key)});
      continue;
    }
    folder.children!.push({type:"file", lifetime:"persistent", name:s.id'''))
edit(c/'EpisodeFilmPreview.tsx',('s => s.id === cur?.chapter','s => (s.sourceScene ?? s.id) === cur?.chapter'),('shotsHref(shotBook.episode, review.id','shotsHref(shotBook.episode, review.sourceScene ?? review.id'))
p=c/'SceneShots.tsx'
edit(p,('import { Link,','import { Link, Navigate,'),('export function SceneShots({ path }: { path: string })','''type Inputs = {scene:string;part:string;info:React.ReactNode;render:(id:string)=>React.ReactNode};
export function SceneShots({ path, inputs }: { path: string; inputs?:Inputs })'''),('const scene = params','const scene = inputs?.scene ?? params'),('const part=params.get("part") ?? undefined;', '''const part=inputs?.part ?? params.get("part") ?? undefined;
  if (index.numbering && !inputs && scene) {
    const [,drama,,episode]=path.split("/");
    const alias=index.aliases?.[part+"_"+scene] ?? index.aliases?.[scene];
    const old=alias && (!part || part===alias.part) ? alias : undefined;
    const q=new URLSearchParams({scene:drama+"/"+episode+"/"+(part ?? old?.part ?? episode)+"_"+(old?.scene ?? scene)});
    for (const name of ["edition","take","check","shot"]) {
      const value=params.get(name);
      if (value) q.set(name,name==="shot" && old ?
        (old.variants?.[params.get("edition") ?? ""] ?? old.shots)[value] ?? value : value);
    }
    return <Navigate replace to={"/seedance-inputs?"+q}/>;
  }'''),('if (!entry && scene &&','if ((!entry || (part && part!==path.split("/").at(-1))) && scene &&'),('<SeriesPage key=', '<SeriesPage inputs={inputs} key='),('<InputLink episode={index.episode} scene={entry.id}/>','{!inputs && <InputLink episode={index.episode} scene={entry.id}/>}'),('<SceneBody key=', '<SceneBody inputs={inputs} key='),('SceneBody({ index, scene }: { index:', 'SceneBody({ index, scene, inputs }: { inputs?:Inputs; index:'),('<Review index=', '<Review inputs={inputs} index='),('SeriesPage({index,scene,part}:{index:', 'SeriesPage({index,scene,part,inputs}:{inputs?:Inputs;index:'),('p===root+"/series.json"','p===root+"/series.json" || p===root+"/local/"+part+"_"+scene+".json"'),('{data.edition===sheet.variants[0].id && <InputLink','{!inputs && data.edition===sheet.variants[0].id && <InputLink'),('<Review key=', '''{inputs && data.edition!==sheet.variants[0].id && <p>历史版本，仅展示该版原片和分镜。<button onClick={()=>switchEdition("")}>返回主版查看完整输入</button></p>}
    <Review inputs={data.edition===sheet.variants[0].id ? inputs : undefined} key='''),('function Review({ index, data }: { index:', '''function ShotState({identity,used,available}:{identity:string;used:boolean;available:boolean}) {
  const [retake,setRetake]=useState(()=>localStorage.getItem(identity)==="1");
  return <div className="ss-state"><strong>{retake?"待重出":used?"已生成 · 已剪入":available?"已生成 · 待选":"待生成"}</strong>
    {available && <button title="仅在本浏览器保存，不提交生成" onClick={()=>{
      if (retake) localStorage.removeItem(identity); else localStorage.setItem(identity,"1");
      setRetake(!retake);
    }}>{retake?"取消重出标记":"标记重出"}</button>}</div>;
}

function Review({ index, data, inputs }: { inputs?:Inputs; index:'''),('className="ss-work"','className={inputs?"ss-work ss-unified":"ss-work"}'),('      <button onClick={() => jumpToSection(".ss-background")}', '      {inputs ? <button onClick={() => jumpToSection(".ss-info")}>场景信息</button> : <><button onClick={() => jumpToSection(".ss-background")}'),('连续性检查</button>','连续性检查</button></>}'),('              <ShotHeading','''              {inputs && <ShotState identity={["retake",index.episode,inputs.part,data.id,s.id,...s.used,...s.other].join("/")}
                used={!!s.used.length} available={!!(s.used.length+s.other.length)}/>}
              <ShotHeading'''),('<SeriesSources shot=', '<SeriesSources unified={!!inputs} shot='),('            </section>\n          </li>', '              {inputs?.render(s.id)}\n            </section>\n          </li>'),('<aside className="ss-info" aria-label="本场资料">','''<section className="ss-info" tabIndex={-1} aria-label={inputs?"场景信息":"本场资料"}>
      {inputs && <><h2>场景信息</h2>{inputs.info}</>}'''),('</aside>\n  </div>;', '</section>\n  </div>;'))
s=p.read_text('utf8');a=s.index('      {totals.total>');b=s.index('      {selected &&',a);ledger=s[a:b];s=s[:a]+s[b:];p.write_text(s.replace('{inputs.info}</>}','{inputs.info}</>}\n'+ledger),'utf8')
p=c/'SeedanceInputsPage.tsx'
edit(p,('export default function SeedanceInputsPage()', 'export default function SeedanceInputsPage()'),('if (!scene && plan?.scene) setParams({ scene: plan.scene },', 'if (plan?.scene && scene!==plan.scene) setParams(q=>{q.set("scene",plan.scene);return q;},'),('  return <div className="seed-page">','''  const [drama,episode,key]=plan.scene.split("/");
  const local=/^(ep\\d+|extra)_(s\\d+)$/.exec(key);
  return <div className={local?"seed-unified":"seed-page"}>'''),('<header><h1>Seedance 输入</h1>', '<header className="seed-head"><h1>{local?"场次核对 · Seedance 输入":"Seedance 输入"}</h1>'),('    {plan.validation &&','''    {local ? <SceneShots key={plan.scene} path={\`ai_videos/\${drama}/episodes/\${episode}\`} inputs={{
      part:local[1],scene:local[2],info:<>
        <p>{plan.labels?.[plan.scene]} · {plan.draft?"未通过审核":plan.model} {plan.format} · 图片 {count("image")}　视频 {count("video")}　音频 {count("audio")}</p>
        {plan.error && <p role="alert">{plan.error}</p>}
        <div className="seed-checks" aria-label="生成前必验"><strong>Validation · 必验</strong>
          {plan.validation?.map(x=><span key={x.label} data-status={x.status}>{x.label} · {x.status==="passed"?"通过":x.reason || "待验证"}</span>)}
        </div></>,
      render:id=>{
        const i=plan.shots?.findIndex(r=>r.shot.toLowerCase()===id) ?? -1;
        const row=plan.shots?.[i];
        return row ? <div className="seed-page"><ShotSection row={row} index={i} drama={drama}/></div> : <p>本镜输入待核验</p>;
      }
    }}/> : <>
    {plan.validation &&'''),('    </>}\n  </div>;\n}', '    </>}\n    </>}\n  </div>;\n}'))
p.write_text('import { SceneShots } from "./SceneShots";\n'+p.read_text('utf8').replace('\\' + chr(96),chr(96)).replace('\\'+'$','$'),'utf8')
with (c/'SceneShots.css').open('a',encoding='utf8') as f:f.write('''
.seed-head,.ss-state,.ss-unified .ss-shortcuts {display:flex;align-items:center;gap:12px;flex-wrap:wrap}
.seed-head {justify-content:space-between;margin:0 auto 14px;max-width:1480px}
.seed-head h1 {font-size:20px}
.seed-head select {max-width:100%;padding:8px;border-radius:6px}
.ss-work.ss-unified {grid-template-columns:minmax(0,1fr)}
.ss-unified .ss-shortcuts {position:sticky;top:0;background:var(--bg,#fff);z-index:3;padding:8px 0}
.ss-unified .ss-info {position:static;max-height:none;overflow:visible}
.ss-unified .ss-info,.ss-unified .ss-shots,.ss-unified [data-shot] {scroll-margin-top:60px}
.ss-state {padding:10px 14px;color:var(--teal);font-size:13px}
.ss-unified .seed-page>section {margin:0;border:0;border-top:1px solid var(--line);border-radius:0}
''')

