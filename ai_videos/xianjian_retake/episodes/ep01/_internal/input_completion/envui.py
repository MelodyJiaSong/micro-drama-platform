from code import edit,ui
c=ui/'components'
edit(c/'SeedanceInputsPage.tsx',('import { SceneShots }', 'import { cardHref } from "../lib/continuity";\nimport { Link } from "react-router-dom";\nimport { SceneShots }'),('type Shot = {','''type Shot = {
  environment?: {deck:string;card:string;title:string;method:string;version:string;gaps:string[];reason:string};'''),('  return <section id={"seed-" + index}>','  const env=row.environment;\n  return <section id={"seed-" + index}>'),('    {row.packages &&','''    {env && <div className="seed-checks">
      <Link to={cardHref("ai_videos/"+drama,env.deck,env.card)}>环境资产主页 · {env.title} ↗</Link>
      <span>母图 {env.version} · 本镜{env.method}</span>
      {env.gaps.length>0 && <span>待补 · {env.gaps.join("、")}</span>}
    </div>}
    {row.packages &&'''),('拟生成 {row.seconds}', '时长 {row.seconds}'))
edit('projects/ai_video_management/apps/api/routes/video_review__route.py',('        result = reg.model_dump(exclude_none=True)','''        result = reg.model_dump(exclude_none=True)
        for key, env in reg.environments.items():
            result["environments"][key]["missing"] = env.gaps()'''))
edit(c/'AssetLibrary.tsx',('type Pack = {','type Pack = { expressions?:{id:string};'),('pack.card,pack.views,pack.portrait,pack.voice','pack.card,pack.views,pack.expressions,pack.portrait,pack.voice'))

