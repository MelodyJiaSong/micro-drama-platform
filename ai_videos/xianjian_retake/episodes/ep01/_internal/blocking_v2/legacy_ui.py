from pathlib import Path
u=Path('projects/ai_video_management/apps/ui/src')
def swap(f,a,b):
    t=f.read_text('utf8')
    if b in t:return
    assert a in t,a
    f.write_text(t.replace(a,b),'utf8')
p=u/'lib/evalSuite.ts'
d=u/'components/evals'
for path in [p,d/'EvalSuitePage.tsx']:
 swap(path,'edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery/_internal/eval_cases/','ai_videos/_internal/eval_cases/')
swap(p,'ai_videos/xianjian_retake/episodes/ep01/_internal/eval_cases/','ai_videos/_internal/eval_cases/st'.removesuffix('st')+'') if 'ai_videos/xianjian_retake/episodes/ep01/_internal/eval_cases/' in p.read_text('utf8') and False else None
p.write_text(p.read_text('utf8').replace('ai_videos/xianjian_retake/episodes/ep01/_internal/eval_cases/','ai_videos/_internal/eval_cases/'),'utf8')
swap(d/'EvalSuitePage.tsx','<EvalCasePanel />','<EvalCasePanel /><a href={mediaUrl(FIXTURE+"/fixture.zip")} download>下载本例独立材料</a>')
m=d/'EvalMaterialLabelsCase.tsx'
m.write_text(m.read_text('utf8').replace('import { Link } from "react-router-dom";','').replace('setData(result);','setData({...result,fixture_root:MATERIAL_LABELS_CASE.definitionPath.slice(0,-10)});').replace('<Link to={data.source_preview}>查看来源预览</Link>','<a href={mediaUrl(data.fixture_root+"/"+data.video)}>查看冻结原片</a>').replace('<h2>Expectation','<a href={mediaUrl(data.fixture_root+"/fixture.zip")} download>下载本例独立材料</a><h2>Expectation'),'utf8')
m=d/'EvalImageCase.tsx'
txt=m.read_text('utf8')
a=txt.index('      const response =')
b=txt.index('      if (active) { setRule',a)
txt=txt[:a]+'''      const dir = item.definitionPath.slice(0,-10);
      const local = (name: string) => {
        if (!/^[a-zA-Z0-9_-]+\\.(png|mp4)$/.test(name)) throw Error("案例文件无效");
        return dir + "/" + name;
      };
      const rule = await fetchFile(dir + "/definition/rubric.json");
      const definition = JSON.parse(rule.content) as Definition;
      if (definition.frame !== result.frame) throw Error("评分规则与案例不匹配");
      result.frame=local(result.frame);
      result.source=mediaUrl(local(result.source));
      if (result.context) result.context=local(result.context);
      definition.frame=result.frame;
'''+txt[b:]
txt=txt.replace('<h2>问题</h2>','''<a href={mediaUrl(item.definitionPath.slice(0,-10)+"/fixture.zip")} download>下载本例独立材料</a>
      <details><summary>更新后的调度示意（不参与真人手部评分）</summary>
        <img width="100%" src={mediaUrl(item.definitionPath.slice(0,-10)+"/review.png")} alt="同镜调度示意" /></details>
      <h2>问题</h2>''')
m.write_text(txt,'utf8')
t=u.parent/'test/eval-suite.test.tsx'
swap(t,'new Response(JSON.stringify({ definition: rubricRule }))','new Response(JSON.stringify({ content: readFileSync(resolve(process.cwd(), "../../../..", ST17_CASE.definitionPath.replace("case.json","definition/rubric.json")), "utf-8") }))')
swap(t,'expect(request.mock.calls[1][0]).toBe("/api/evals/rubrics/st17_v1");','expect(new URL(String(request.mock.calls[1][0]),"http://localhost").searchParams.get("path")).toBe(ST17_CASE.definitionPath.replace("case.json","definition/rubric.json"));')

