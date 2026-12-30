from shore import *
def give():
 old=rd(dest/'preview.json');rpt=rd(F/'verify.json');movie=F/'film.mp4'
 mixed=rd(F/'sound.json')
 assert old['sha256']==sha(cut/'master.mp4')=='84d30d25eb3b9e7886335876f23bd7d060a13aefc2a57167edc087f357567173'
 h=sha(movie);assert h==rpt['sha']and rpt['count']==N and not rpt['flat']and not rpt['black']
 assert sha(F/'mix.m4a')==mixed['sha']
 def tracks(p):
  return subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(p),'-map','0:a','-c','copy','-f','hash','-']).decode().strip()
 assert tracks(movie)==tracks(F/'mix.m4a')
 x=quality();assert x['lines']==30
 folder=screen/'_internal'/h[:12]
 items=[];rows=rd(room/'edit.json')['shots']
 rows[-1]['stop']=N;words=rd(F/'cues.json')
 changes={237:'向大夫求救，回看病榻',705:'小虎叫来大夫',4046:'循声回头，叶下睁开红眼',4289:'认出更大的叶妖',7843:'想起病榻上的婶婶',10381:'第六尊从雾里露出来',14119:'蓝衫和发簪',14169:'把白巾搭回树桩',14329:'背过身，拱手求丹'}
 for v in rows:
  for edge in ('frame','stop'):v[edge]={10017:10002,10384:10381}.get(v[edge],v[edge])
 for j,v in enumerate(rows):
  a,b=v['frame'],v['stop'];t=changes.get(a,v['title'].split(' · ',2)[-1])
  v['words']=' '.join(w for i,k,w in words if min(k,b/24)-max(i,a/24)>.06)
  pic=folder/('frame_%03d.jpg'%j)
  assert pic.exists()
  it=fc('s',a,b,t,v['chapter'],int(v['shot'][2:]),pic,v['words'])
  v['title']=it['title'];items.append(it)
 assert len(rows)==238
 x.update(shots=rows,previous=old['sha256'],duration=N/24,frame=N,sha=h,verification=rpt,changes=rd(F/'patches.json'),currentAudio=mixed)
 x['mix']['fightvoice']=mixed['fightvoice']
 save(screen/'_internal/edit.json',x)
 heads={q['id']:q['title'] for q in old['chapters']}
 links=[('上一剪对比',dest),('实机 · 林战与风咒',lit),('实机 · 莲池与水月宫',lotus),('实机 · 桃花泉与追雷',game),('实机 · 六像走法',P/'ep04_lotus_path'),('对照有声分镜',whole)]
 for _,g in links:assert (R/rd(g/'preview.json')['video']).is_file()
 tips=['病榻前求医、林战、荷叶阵、泉边初遇和水月宫取药。进度条可定位到每一个镜头。','林战六句心声已配音。'if mixed['fightvoice']else'林战的六句心声用字幕呈现，配音尚未返回。','荷叶阵和泉边的心声以字幕呈现，往事回声另标「回忆」。雷声沿用实机的七次追击。']
 publish(screen,movie,items,'第 3 集 · 仙灵岛 · 精剪版','12 分 14 秒 · 720p · 19 场',heads,tips,links)
 assert rd(screen/'preview.json')['sha256']==h
 print('review',url(screen),flush=True)
def navlink():
 nav=A/'_internal/review_navigation.json';prior=sha(nav);o=rd(nav);k='sceneCuts'
 assert sha(F/'film.mp4')==rd(screen/'preview.json')['sha256']
 snap=F/'nav_before.json'
 if not snap.exists():shutil.copy2(nav,snap)
 tag='s23-s43-v4'
 assert all(x['id']!=tag or x['path']==rel(screen)for x in o[k])
 row=dict(id=tag,title='第 3 集 · 仙灵岛 · 精剪版',path=rel(screen),part='ep03')
 o[k]=[row]+[x for x in o[k] if x['path']!=rel(screen)]
 if o!=rd(nav):write(nav,o,prior)
 assert rd(nav)[k][0]==row
 for g in [lit,game,lotus,dest,whole,P/'ep04_lotus_path']:
  f=g/'preview.json';prior=sha(f);q=rd(f)
  link=dict(label='第三集精剪版',href=url(screen))
  q['navigation']=[link]+[x for x in q.get('navigation',[])if x['href']not in (url(screen),url(dest))]
  if q!=rd(f):write(f,q,prior)
 print('visible in edit nav',flush=True)
if __name__=='__main__':
 if 'nav'in sys.argv:navlink()
 else:give()

