from code import edit,ui
edit(ui/'components/ProductionCards.tsx',('function Detail({ drama,','''type EnvironmentInfo = {
  status:string; simulation:string; limitations:string; missing:string[];
  materials:string[]; anchors:string[]; master:{version:string};
};

function EnvironmentStatus({drama,id}:{drama:string;id:string}) {
  const [env,setEnv]=useState<EnvironmentInfo>();
  useEffect(()=>{
    const abort=new AbortController();
    fetch("/api/asset-library?drama="+encodeURIComponent(drama.split("/").at(-1)!),{signal:abort.signal})
      .then(r=>r.ok?r.json():null)
      .then(data=>{if(!abort.signal.aborted)setEnv(data?.environments?.[id]);})
      .catch(()=>{});
    return ()=>abort.abort();
  },[drama,id]);
  if (!env) return null;
  return <section className="seed-checks" aria-label="环境包必验">
    <strong>环境资产 · 母图 {env.master.version} · {env.status==="current"?"已定稿":"待审"}</strong>
    {env.materials.length>0 && <span>材质 · {env.materials.join("、")}</span>}
    {env.anchors.length>0 && <span>固定陈设 · {env.anchors.join("、")}</span>}
    <span>Blender · {env.simulation}　{env.limitations}</span>
    {env.missing.length>0 && <span data-status="failed">待补 · {env.missing.join("、")}</span>}
  </section>;
}

function Detail({ drama,'''),('        <p>{card.summary}</p>','''        <p>{card.summary}</p>
        {book.groups.some(g=>g.kind==="background" && g.cards.includes(card)) &&
          <EnvironmentStatus drama={drama} id={card.id}/>}'''))

