from pathlib import Path
M=Path(__file__).resolve().parent;N=M.parent/'lotus_cine117'
a=(N/'build.py').read_text('utf8').replace('水阵 · 117','水阵 · 118').replace('pilot.blend','full.blend').replace('spans=[(4,11),(28,34),(69,75),(84,91)]','spans=[(1,95)]')
a=a.replace("if n.startswith(('客房'","if n.startswith(('仙灵洞天','碑面','客房'")
a=a[:a.index('for j,(b,parts) in enumerate(guards):')]+(M/'env.py').read_text('utf8')+'\nfor j,(b,parts) in enumerate(guards):\n if j==5:\n'+a[a.index('  for ix,o in enumerate(parts):'):]
a=a.replace('  if n<=11:',(M/'actions.src').read_text('utf8')+'\n  elif n<=11:')
a=a.replace('  if n>=84:\n   hs=1;', '  if n>=76:\n   hs=1;').replace('record(hammer,fr,tip,(0,0,yaw(-R)),hs)','record(hammer,fr,tip,(0,0,rot if n<=68 else yaw(-R)),hs)').replace('run=1 if n>=90 else 0','run=1 if n in (2,3,90,91) else 0')
a=a.replace('  record(pool,fr,raft);','''  if n not in (35,36,57,58,59):
   record(second,fr,scale=.00001);record(deco,fr,scale=.00001)
  if n<65 or n>67:record(talis,fr,scale=.00001)
  record(pool,fr,raft);''')
a=a.replace('  v=cal[','  v=cal[')
a=a.replace("def bake():","def bake():")
a=a.replace("s.render.filepath='//cine/f####'","s.render.filepath='//cine/f####'\nfor fnt in list(bpy.data.fonts):\n if not fnt.users:bpy.data.fonts.remove(fnt)")
(M/'build.py').write_text(a,'utf8')
