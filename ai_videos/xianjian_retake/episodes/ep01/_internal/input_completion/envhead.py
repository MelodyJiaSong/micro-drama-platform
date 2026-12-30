from code import edit,ui
c=ui/'components'
edit(c/'ProductionCards.tsx',('        <EngineComparison env={env}/>\n',''),('    {card.studies && study &&','''    {env?.comparison && <EngineComparison env={env}/>}
    {book.groups.some(g=>g.kind==="characters" && g.cards.includes(card)) &&
      (book.groups.some(g=>g.id==="npc120" && g.cards.includes(card))
        ? <p>游戏原页 · 仅供研究，未按角色身份核验制作包。</p>
        : <Link className="pc-primary" to={"/asset-library?"+new URLSearchParams({
            drama:drama.split("/").at(-1)!,category:"角色",
            subject:card.id==="leafimp"?"c72":card.id==="leafspirit"?"c73":card.id
          })}>查看人物资产包与验收状态 ↗</Link>)}
    {card.studies && study &&'''))
edit(c/'AssetLibrary.tsx',('  const list=Array.from(names.entries());','''  for (const p of data.packages) if (names.has(p.characterId)) names.set(p.characterId,p.character);
  const list=Array.from(names.entries());'''),('id:string; characterId:string; stage:', 'id:string; character:string; characterId:string; stage:'),(' 套在用 · ', ' 套在用 · {data.packages.filter(p=>p.status==="current"&&p.missing?.length===0).length} 套验收完成 · '))

