from pathlib import Path
p=Path('projects/ai_video_management/apps/ui/test/eval-suite.test.tsx')
t=p.read_text('utf8').replace('resolve(root, "specs/development/ai_video_management/_internal/eval_suite/cases", id, "rubric.json")','resolve(root, item.definitionPath.replace("case.json", "definition/rubric.json"))').replace('new Response(JSON.stringify({definition}))','new Response(JSON.stringify({content:JSON.stringify(definition)}))')
t=t.replace('import { EVAL_MODULES,','import { INDEPENDENT_CASES, EVAL_MODULES,')
t+="""
it("每个冻结用例独占左栏入口，图、定义、脚本压缩包都在自己的目录", () => {
  mount("/evals/dataset");
  const nav = within(screen.getByRole("navigation", {name:"Eval Suite 导航"}));
  const roots = new Set<string>();
  for (const entry of INDEPENDENT_CASES) {
    expect(nav.getByRole("link", {name:entry.label})).toHaveAttribute("href", entry.path);
    expect(roots.has(entry.folder)).toBe(false);
    roots.add(entry.folder);
    const base = resolve(process.cwd(),"../../../..",entry.folder);
    const report = JSON.parse(readFileSync(resolve(base,"case.json"),"utf8"));
    const hashes = JSON.parse(readFileSync(resolve(base,"manifest.json"),"utf8"));
    expect(report.id).toBe(entry.slug);
    for(const f of [report.before.image,report.after.image,"run.py","before/input.json","after/input.json"]){
      expect(resolve(base,f).startsWith(base)).toBe(true);
      expect(hashes[f]).toMatch(/^[0-9a-f]{64}$/);
    }
  }
  expect(roots.size).toBeGreaterThanOrEqual(19);
});
"""
p.write_text(t,'utf8')
