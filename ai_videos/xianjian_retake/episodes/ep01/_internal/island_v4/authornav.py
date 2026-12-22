from showisle import *
pre=E/'previews';meeting=pre/'first_meeting_zl75';game=pre/'ep03_guard_study'
root=A/'_internal'; bookfile=root/'continuity.json';navfile=root/'review_navigation.json'
episodes=[('ep03','s32-s33',w,'林战 · 实速白模 21 秒'),('ep04','s34-s37',a,'迷宫 · 回头是岸 5 分 41 秒'),('ep04','s38-s43',meeting,'初遇 · ZL75 有声分镜')]
reels=[('g85',pre/'foe_leafimp','绿叶小妖 · 近扑与受击'),('g86',pre/'foe_leafspirit','绿叶妖精 · 风咒与近扑'),('g87',pre/'foe_c40','罗刹鬼婆 · 逼近与围拢'),('g88',game,'林战 · 十段实机慢放'),('g89',m,'莲池 · 实机分镜全程')]
def update():
 prev={z:z.read_bytes() for z in [bookfile,navfile]}
 b=rd(bookfile);n=rd(navfile)
 for f in prev:
  bak=I/('before_spar_'+f.name)
  if not bak.exists():bak.write_bytes(prev[f])
 for code in ['c72','c73','c40']:
  q=rd(I/(code+'foe.json'))
  c=next(c for g in b['groups']for c in g['cards']if c['id']==q['id'])
  if code=='c40':
   q['summary']=c['summary'] if '眉眼'in c['summary']else q['summary']
  q['sources']+= [s for s in c['sources']if not s.get('replay',{}).get('video','').startswith(rel(pre)+'/foe_')]
  assert 'studies'not in c or c['studies']['title']==q['studies']['title']
  c.update(q)
  main=fold(code)/(fold(code).name+'.md')
  s=main.read_text('utf8')
  if 'skills/动作卡.md'not in s:
   (I/(code+'prior.md')).write_text(s,'utf8')
   s='# '+q['id']+'\n'if not s else s
   lead='\n\n'.join([s.split('\n')[0],q['summary'],'[查看动作卡与原速实机](skills/动作卡.md)',q['evidence'],q['studies']['note']])
   main.write_text(lead+'\n\n'+s[s.find('!['):]if '![' in s else lead+'\n','utf8')
 paths={rel(t)for _,_,t,_ in episodes}|{rel(t)for _,t,_ in reels}|{rel(r)}
 for group in ['sceneCuts','scenePreviews','sourceReels']:
  n[group]=[x for x in n[group]if x['path']not in paths]
 # Keep the existing episode reels first. Additional cuts remain independent review units.
 for part,key,dest,title in episodes[::-1]:
  rows=n['scenePreviews']
  for x in rows:
   if x['id']==key:
    assert 'block_' in x['path'] and not x.get('part')
    x['id']=key.split('-')[0]+'-'+key.split('-')[0];x['title']='旧版 · '+x['title']
  i=next(i for i,v in enumerate(rows)if v.get('part')==part and '-'in v['id'])
  rows.insert(i+1,dict(part=part,id=key,path=rel(dest),title=title))
 n['sceneCuts'].insert(0,dict(id='s23-s34',part='ep03',title='救婶 · 修订试剪与林战白模',path=rel(r)))
 for key,dest,name in reels[::-1]:
  n['sourceReels'].insert(0,dict(id=key,path=rel(dest),title=name,collection='妖怪动作 · 原速与慢放'if dest!=m else '仙灵岛 · 探路'))
 for group in ['sceneCuts','scenePreviews','sourceReels']:
  assert len(set(t['id']for t in n[group]))==len(n[group]),group
 assert len({t['path']for group in ['sceneCuts','scenePreviews','sourceReels']for t in n[group]})==sum(len(n[group])for group in ['sceneCuts','scenePreviews','sourceReels'])
 for dest in paths:assert (R/dest/'preview.json').exists()
 for f,v in [(navfile,n),(bookfile,b)]:
  tmp=f.with_suffix('.cardedit');wr(tmp,v);assert f.read_bytes()==prev[f];tmp.replace(f)
 common=[('救婶试剪',r),('林战白模',w),('迷宫分镜',a),('迷宫实机',m),('泉边初遇',meeting)]
 field=[('四战慢放',game),('小妖原速',pre/'foe_leafimp'),('大妖原速',pre/'foe_leafspirit')]
 for title,dest in common+field:
  page=rd(dest/'preview.json')
  entries=common+([field[0]]if dest==r else field if dest==w else [])if(title,dest)in common else [('林战白模',w)]+field
  page['navigation']=[dict(label=label,href=link(p))for label,p in entries if p!=dest];wr(dest/'preview.json',page)
 print('nav',len(paths))
if __name__=='__main__':update()
