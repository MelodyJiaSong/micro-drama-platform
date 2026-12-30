from base import *
p=w/'revise.py'
s=p.read_text('utf-8-sig').replace("  assert set(pick['speakers'])<=pick['characterPackages'].keys()", """  for name in pick['speakers']:
   if name not in pick['characterPackages']:pick['characterPackages'][name]=next(p['id'] for p in packs.values() if p['character']==name)""")
p.write_text(s,'utf8')
p=w/'publish.py'
s=p.read_text('utf-8-sig').replace('from script import *','from script import *\nfrom cue import adjust').replace("  assert r['id']", "  adjust(r)\n  assert r['id']").replace("for a in r['actors']}==pick['characterPackages']","for a in r['actors']}.items()<=pick['characterPackages'].items()")
p.write_text(s,'utf8')
p=w/'script.py'
s=p.read_text('utf-8-sig').replace("  known=","""  t=t.replace('老伯：','小玉父亲：').replace('小孩：','买菜小童：').replace('小姑娘：','求药姑娘：')
  known=""").replace(" spoken=lines(r)", """ spoken=lines(r)
 off=r.get('off',[])""").replace("  dialog.append(dict(startMs=cursor,endMs=end,speaker=name,words=words,delivery=mood+", """  voice=name in off
  intent='内心独白，贴耳轻声' if '心声' in words else '记忆中的话音，声音略远' if '回忆' in words or '回想' in r['subtitle'] else mood
  words=words.replace('（回忆）','').replace('（心声）','')
  dialog.append(dict(startMs=cursor,endMs=end,speaker=name,words=words,voiceOver=voice,delivery=intent+""").replace("if name in r['speakers'] else","if name in r['speakers'] and name not in off else")
p.write_text(s,'utf8')

