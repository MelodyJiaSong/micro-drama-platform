from renderjoined import *
from collections import Counter
from pathlib import Path
import shutil,re
sid='s23-s43-v2'
def bake():
 aac=Z/'final.m4a'
 assert movie.stat().st_size>10000000
 shotlist=[];chapters=[];maplist=[];idx=Counter();parts=[];new=rd(Z/'inserts.json')
 for fid,doc,off,until,path in [('rescue',one,0,t2,r),('puzzle',mid,t2,t3,cut),('meeting',three,t3,n,spring)]:
  parts.append(dict(id=fid,source=rel(path),frame=off,end=until))
  for ch in doc['chapters']:
   z=ch.copy();z['t']+=off/24
   if any(x['id']==z['id']for x in chapters):continue
   chapters.append(z)
  for j,entry in enumerate(doc['items']):
   z=dict(entry);chapter=z['chapter'];idx[chapter]+=1
   orig=entry['shot'];first=off+round(entry['t']*24);end=min(until,off+round(entry['end']*24));assert end>first
   if fid=='puzzle':
    for info in new:
     if j+1==info['i']:z.update(title=info['title'],detail=info['title'],image=info['image'],note=info['title'])
   z['shot']='st'+str(idx[chapter]);z['t']=first/24;z['end']=end/24
   z['title']=chapter.upper()+' · '+z['shot']+' · '+z['title']
   z['badge']='%.2f 秒'%((end-first)/24)
   jpg=work/('%s_%s.jpg'%(chapter,z['shot']));shutil.copy2(R/z['image'],jpg);z['image']=rel(jpg)
   if fid=='rescue' and chapter in ('s32','s33'):
    z['subtitle']=' '.join('（心声）'+line for aa,bb,line in rd(w/'_internal/sources.json')['monologue'] if aa+162.70833<z['end'] and bb+162.70833>z['t'])
   if fid=='meeting' and j in (21,22):z['subtitle']='（心声）走了？就回头看一眼。'if j==21 else'说好了不许回头！'
   if fid=='rescue' and j==29:z['subtitle']='他把破天锤裹进布包，系紧包带。'
   shotlist.append(z)
   maplist.append(dict(frame=first,stop=end,scene=chapter,shot=z['shot'],origin=fid,originShot=orig,originOrdinal=j+1))
 assert len({(x['chapter'],x['shot'])for x in shotlist})==len(shotlist)
 assert all(x['stop']==y['frame']for x,y in zip(maplist,maplist[1:]))and maplist[0]['frame']==0 and maplist[-1]['stop']==n
 assert all(next(x for x in shotlist if x['chapter']==c['id'])['t']==c['t']or abs(next(x for x in shotlist if x['chapter']==c['id'])['t']-c['t'])<.002 for c in chapters)
 timeline=dict(fps=24,frames=n,parts=parts,shots=maplist,assembly=rd(Z/'recipe.json'),audio=rd(Z/'mix_plan.json'),source_edits={rel(p):sha(p)for p in [r/'_internal/edits.json',spring/'_internal/edits.json',Z/'middle.json',I/'fullmiddle.py',Z/'final.m4a']},sources=rd(Z/'middle.json')['edits'])
 wr(work/'timeline.json',timeline)
 rev=sha(work/'timeline.json')[:9];dst=root/('Island_'+rev+'.mp4')
 if not dst.exists():
  temp=Z/'temp_master.mp4'
  subprocess.run(['ffmpeg','-y','-v','error','-i',movie,'-i',aac,'-map','0:v','-map','1:a','-t',str(n/24),'-c','copy','-movflags','+faststart',temp],check=True)
  temp.replace(dst)
 result=json.loads(subprocess.check_output(['ffprobe','-v','error','-of','json','-show_entries','stream=codec_name,nb_frames,width,height,duration,r_frame_rate:format=duration',dst]))
 print('probe',result,flush=True)
 assert int(result['streams'][0]['nb_frames'])==n and abs(float(result['format']['duration'])-n/24)<.035
 print('chapters',len(chapters),'shots',len(shotlist),'len',n/24)
 publish(root,dst,'第 3 集 · 仙灵岛｜完整连看版','ep03',shotlist,chapters,'修订有声预览 · 从病榻到庙会之约。原有视频、实速动作白模和电影分镜合剪，保留迷宫完整篇幅。',[
 '分场编号沿用制作索引，镜号按本次剪辑顺序重排。两段叠化从新画面进入时开始计时。删去街头岔谈，接求船出海。',
 '林战采用 21 秒白模。莲池保留六击、雪莲子、观音题字、五道灵符和返回阵心。迷宫实机对照与整段白模另有入口。',
 '泉边用 ZL75 新人物卡制作的分镜，以完整衣装洗发交代初遇。对白为原声试音，新增心声及个别动作、警告暂用字幕。',
 '尚未重拍和锁片。整段审看版供判断故事、节奏与音乐，未做正式成片验收。'],[('林战白模',w),('迷宫实机对照',a),('泉边分镜',spring),('旧版初剪',E/'previews/ep03_island_cut')])
 page=rd(root/'preview.json');page['editVersion']=rev
 wr(root/'preview.json',page);wr(work/'probe.json',result)
def register():
 nav=A/'_internal/review_navigation.json';old=nav.read_bytes();doc=rd(nav);items=doc['sceneCuts']
 news=dict(id=sid,part='ep03',title='第 3 集 · 仙灵岛 · 完整连看预览',path=rel(root))
 assert all(x['id']!=sid or x['path']==rel(root)for x in items)
 doc['sceneCuts']=[news]+[x for x in items if x['path']!=rel(root)]
 assert any(x['path'].endswith('ep03_island_cut')for x in items)
 bk=Z/'before_fullnav.json'
 if not bk.exists():bk.write_bytes(old)
 tmp=Z/'update.json';wr(tmp,doc);assert nav.read_bytes()==old;tmp.replace(nav)
 for dest in (r,w,a,spring,m):
  p=dest/'preview.json';z=rd(p)
  z['navigation']=[dict(label='仙灵岛 · 完整连看',href=link(root))]+[x for x in z['navigation']if x['href']!=link(root)]
  wr(p,z)
 f=E/'EP03-review.md';s=f.read_text('utf8')
 lines=[v for v in s.splitlines()if 'ep03_island_full'not in v]
 pos=next(i for i,v in enumerate(lines)if v.startswith('|---'))+1
 lines.insert(pos,'| **仙灵岛 · 完整连看预览** | [网页审看](http://localhost:8766'+link(root)+') | [本机视频](previews/ep03_island_full/'+Path(rd(root/'preview.json')['video']).name+') | 11:39.71 |')
 f.write_text('\n'.join(lines)+'\n','utf8')
 print('nav published',link(root))
if __name__=='__main__':
 if 'nav'not in sys.argv:bake()
 if 'no_nav'not in sys.argv:register()

