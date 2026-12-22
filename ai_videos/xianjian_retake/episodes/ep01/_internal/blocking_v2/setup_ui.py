from pathlib import Path
u=Path('projects/ai_video_management/apps/ui/src')
def edit(f,a,b):
 p=u/f;t=p.read_text('utf8')
 if b in t:return
 assert a in t,(f,a)
 p.write_text(t.replace(a,b,1),'utf8')
p='components/evals/'
edit('lib/evalSuite.ts','export const EVAL_TEST_CASES = [FIRST_TEST_CASE,','export const BLOCKING_CASE = {path: "/evals/dataset/pal-ep01", label: "EP01 · 分镜与资料包回归"};\nexport const EVAL_TEST_CASES = [BLOCKING_CASE, FIRST_TEST_CASE,')
edit(p+'EvalSuitePage.tsx','import { EvalCaseCatalog }','import { EvalBlockingCases } from "./EvalBlockingCases";\nimport { BLOCKING_CASE } from "../../lib/evalSuite";\nimport { EvalCaseCatalog }')
edit(p+'EvalSuitePage.tsx','  const imageCase =','  if (pathname === BLOCKING_CASE.path) return <EvalBlockingCases />;\n  const imageCase =')
edit(p+'EvalCaseCatalog.tsx','import { FIRST_TEST_CASE,','import { BLOCKING_CASE, FIRST_TEST_CASE,')
edit(p+'EvalCaseCatalog.tsx','aria-label="Test Case 案例库">','''aria-label="Test Case 案例库">
    <section className="test-case-finding"><h2><Link to={BLOCKING_CASE.path}>{BLOCKING_CASE.label}</Link></h2>
      <p>仙剑重拍 · 对照 v1 和新版的实测数据。检查参考泄漏、表演段、道具交接、图像与时间轴。</p>
    </section>''')
css=u/p/'EvalSuite.css'
if '.pal-eval' not in css.read_text('utf8'):
 with css.open('a',encoding='utf8') as out:out.write("""
.pal-eval { overflow-x:auto; font-size:14px; line-height:1.55; }
.pal-eval > div { min-width:550px; display:grid; grid-template-columns:42px 1fr 18% 18%; gap:14px; padding:12px 6px; border-bottom:1px solid var(--border); }
.pal-eval > div:target {background:var(--bg-active);}
.pal-eval span { min-width:0; }
""")
edit("lib/continuity.ts","interface SceneVideo { id: string;", "interface SceneVideo { audio?: boolean; id: string;")
edit("lib/continuity.ts","new URLSearchParams({ path: scene.path })",'new URLSearchParams({ path: scene.path, ...(scene.audio ? {audio:"1"} : {}) })')
edit("lib/episodePreview.ts","  note?: string; detail?: string; image?: string;", "  shot?: string; note?: string; detail?: string; image?: string;")
edit("lib/episodePreview.ts",'    return { scene, shot: `st${number}`, label: `Scene ${index + 1} · st${number}`,','''    const shot = item.shot && /^st[1-9]\\d*$/.test(item.shot) ? item.shot : `st${number}`;
    return { scene, shot, label: `Scene ${index + 1} · ${shot}`,''')

