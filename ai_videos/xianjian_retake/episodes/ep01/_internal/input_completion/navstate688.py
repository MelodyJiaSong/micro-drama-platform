from code import *
edit(ui/'App.tsx',('useContinuity(tree, needsAssets ? target : "")','useContinuity(tree, needsAssets ? target : "", params.get("drama"), params.get("instance"))'))
edit(ui/'lib/continuity.ts',('tree:SpatialTree,sites:Site[]):TreeNode{','tree:SpatialTree,sites:Site[],selected?:string):TreeNode{'),('    const source=sites.find(s=>s.id===n.site)?.instances.find(i=>i.id===n.site);\n    const cards=source?.areas.find(a=>a.id===n.area)?.cards||[];', '''    const owner=sites.find(s=>s.id===n.site);
    const state=owner?.instances.find(i=>i.id===selected);
    const source=state?.areas.some(a=>a.id===n.area)?state:owner?.instances.find(i=>i.id===n.site);
    const cards=source?.areas.find(a=>a.id===n.area)?.cards||[];'''),('navigation_href:spaceHref(drama,id),','navigation_href:spaceHref(drama,id,state?.id),'),('  spatial?:SpatialTree;','  selectedInstance?:string;\n  spatial?:SpatialTree;'),('spaceTree(drama,base,book.spatial,book.sites);','spaceTree(drama,base,book.spatial,book.sites,book.selectedInstance);'),('export function useContinuity(tree: TreeNode | null, assetTarget: string)', 'export function useContinuity(tree: TreeNode | null, assetTarget: string, drama?:string|null, instance?:string|null)'),('  const navigation = useMemo(() => tree && withContinuity(tree, books, captures), [tree, books, captures]);','''  const navigation = useMemo(() => {
    const current=drama && instance && books[drama] ?
      {...books,[drama]:{...books[drama],selectedInstance:instance}} : books;
    return tree && withContinuity(tree,current,captures);
  }, [tree,books,captures,drama,instance]);'''))
p=ui.parent/'test/environment-library.test.tsx'
edit(p,('import type {SpatialTree}', 'import {spaceTree,type SpatialTree}'))
with p.open("a",encoding="utf8") as f:f.write('''
it("空间树保留选中的状态和机位，未变化的房间回到基准来源",()=>{
  const treeFor=(data:typeof sites)=>JSON.stringify(spaceTree("ai_videos/demo","space",tree,data,"after"));
  expect(treeFor(sites)).toContain("id=door&instance=after");
  const changed=structuredClone(sites);
  changed[0].instances[1].areas=[];
  expect(treeFor(changed)).toContain("id=door&instance=before");
  expect(treeFor(changed)).toContain("space=hall&instance=after");
});
''')

