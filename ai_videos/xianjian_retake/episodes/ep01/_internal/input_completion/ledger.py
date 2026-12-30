from code import ui
p=ui/'components/SceneShots.tsx'
s=p.read_text('utf8');a=s.index('      {totals.total>');b=s.index('</details>}',a)+len('</details>}')
ledger=s[a:b].strip()[1:-1]
s=s[:a]+'      {inputs && ledger}'+s[b:]
s=s.replace('  return <div className={inputs?"ss-work', '  const ledger = '+ledger+';\n  return <div className={inputs?"ss-work').replace('      {selected && !focus','      {!inputs && ledger}\n      {selected && !focus')
p.write_text(s,'utf8')

