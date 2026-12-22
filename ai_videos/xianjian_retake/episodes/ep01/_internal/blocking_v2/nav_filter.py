from pathlib import Path
d=Path('projects/ai_video_management/apps/ui')
p=d/'src/lib/continuity.ts'
t=p.read_text('utf8').replace('const children = node.children.map(c => withContinuity(c, books, captures));','const children = node.children.filter(c => c.path !== "ai_videos/_internal").map(c => withContinuity(c, books, captures));').replace('return children.every((c, i) => c === node.children![i]) ? node', 'return children.length === node.children.length && children.every((c, i) => c === node.children![i]) ? node')
p.write_text(t,encoding='utf8')
p=d/'test/continuity.test.tsx'
with p.open('a',encoding='utf8') as f:f.write('''
it("独立测试样本不投影成剧目", () => {
  const children: TreeNode[] = ["xianjian_retake","_internal"].map(name => ({type:"directory", name, path:"ai_videos/"+name}));
  const node: TreeNode = {name:"AI Videos", path:"ai_videos", type:"directory", children};
  expect(withContinuity(node, {}).children?.map(x=>x.name)).toEqual(["xianjian_retake"]);
  expect(node.children).toHaveLength(2);
});
''')
