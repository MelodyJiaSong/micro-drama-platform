from reedtail import *
sys.path.insert(0,str(R))
from tools import shot_pack as sp,reference_use
import datetime
alljobs,issue=sp.episode_problems(E);assert not issue
by={j['id']:j for j in alljobs}
keys=rd(W/'keys.json');plan=rd(W/'timeline.json')
images={};packets={};texts=[];problems=[];seen_subs=[];events=[]
preamble="""你是首次接触本片的独立观众，只评本批拍摄文本与参考图。前情，逍遥在码头得知婶婶出事，急奔客栈。第三集已保留的开头是他见婶婶病危，向小虎打听仙灵岛，向门口陌生客询问。他给了一柄破天锤，告知砸完六具石武士才能到仙宫，又递了避瘴的药丸。逍遥为救人吞药，收好锤，请船家冒雨送他上岛。S27与31只补下列三个镜头，船夫吩咐他早去早回，他背身道谢后冲进林中。下面按时间排列，M为剪辑时的心声字幕或前段声音回忆，完全不在视频生成参考中。每组先给调度再列对白。请判断故事、动机、走位和物件是否清楚可信，是否愿意看下去。区分必须改的矛盾与执行风险。只对投拍前资料负责，未看正片，不评价成片。"""
for k in keys:
 j=by[k];p=sp.shot_dir(E,j['scene'],k)/sp.PACK
 assert not sp.model_problems(j,'seedance2.5') and not j.get('stale'),k
 if 'verify' in sys.argv:
  assert sp.state(p,j)=='ok',k
  m=rd(p/'manifest.json')
  assert not reference_use.inspect_pack(R,E,p,m)
  assert (p/'prompt.txt').read_text(encoding='utf8').strip()==sp.filled(j['text'],j['refs']).strip()
  packets[k]=sha(p/'manifest.json')
  for ref in m['refs']:
   assert sha(p/ref['file'])==sha(R/ref['src'])==ref['sha256']
   assert ref['kind'] in ('image','audio')and (p/ref['upload']).is_file()
 for ref in j['refs']:
  if ref['kind']=='image':images[ref['key']]=ref['path']
 t=plan[k];s=t['scene']
 subs=list(dict.fromkeys(x['subtitle']for x in rows[s][t['start']-1:t['end']] if x.get('subtitle')and x['subtitle']not in spoken))
 unique=[]
 for txt in subs:
  if any(txt in a for a in seen_subs):continue
  seen_subs.append(txt);unique.append(txt);events.append([k,txt])
 subs=unique
 texts.append(sp.filled(j['text'],j['refs'])+('\nM '+ ' / '.join(subs)if s>=32 and subs else ''))
if 'verify' in sys.argv:
 for k in rd(W/'jobs.json'):
  j=by[k];p=sp.shot_dir(E,j['scene'],k)/sp.PACK
  assert sp.state(p,j)=='ok' and not j.get('stale'),k
 wr(W/'validated.json',dict(packs=packets,keys=len(keys),jobs=len(rd(W/'jobs.json')),assets=len(images),preview=v['sha256'],when=str(datetime.datetime.now())))
 print('checked',len(packets),len(rd(W/'jobs.json')),len(images));quit()
wr(W/'subtitle_once.json',events)
brief=preamble+'\n\n'+'\n\n'.join(texts)
h=hashlib.sha256(brief.encode('utf8')).hexdigest()[:12]
aud=R/'.audit/adhoc_agents/2026-12-22'/('ep03_reed_'+h);aud.mkdir(exist_ok=True,parents=True)
(aud/'review.txt').write_text(brief,'utf8')
grid('island_release/identity',list(images.items()),5,245,138)
shutil.copyfile(W/'identity.jpg',aud/'identity.jpg')
doc=dict(at=str(datetime.datetime.now()),question=brief,refs={rel(aud/'identity.jpg'):sha(aud/'identity.jpg')},work=rel(aud),hash=h,files={rel(f):sha(f) for f in [W/'keys.json',W/'timeline.json',E/'prompts.json',E/'filming.json']})
if not (aud/'dispatch.json').exists():wr(aud/'dispatch.json',doc)
wr(W/'dispatch.json',dict(source=sha(aud/'dispatch.json'),path=rel(aud/'dispatch.json')))
print(rel(aud),len(brief),len(images))
