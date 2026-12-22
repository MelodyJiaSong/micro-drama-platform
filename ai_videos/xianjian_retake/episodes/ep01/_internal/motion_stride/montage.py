from live_plan import *
import editing,screen,qc_edit,sluice_tools
from editing import Cut,ffcmd,frames,write_caps,SR
import hashlib,math,copy
stage=t/'edit'
stage.mkdir(parents=True,exist_ok=True)
for lib in (editing,screen,qc_edit,sluice_tools):
 lib.work=t;lib.stage=stage
previous=ep/'previews/s1_waterfall_cut'
release=ep/'previews/s1_stride_cut'
movie=stage/'s1_stride_cut.mp4'
package=release/'_internal'
oldedit=z/'edit'
source=read(oldedit/'edl.json')
sound=read(oldedit/'mix.json')
assert sha(previous/'s1_waterfall_cut.mp4')==read(oldedit/'qc.json')['sha']==read(previous/'preview.json')['sha256']
def slug(src,piece):
 return Path(piece['key']).stem+'_'+hashlib.sha256(json.dumps([src,piece],sort_keys=True).encode()).hexdigest()[:15]+'.mp4'
def take(k):
 row=read(t/'ledger'/('ep1_s1_'+k+'.json'))
 assert row['status']=='stored'and sha(root/row['path'])==row['sha']
 return row['path']
def retained():
 for name,asset in source['sources'].items():
  if '/'in name:continue
  assert sha(root/asset['file'])==asset['sha256']
  file='ep1_s1_'+name+'.json'
  row=read(z/'ledger'/file)
  assert row['status']=='stored'and row['sha']==asset['sha256']
  save(t/'ledger'/file,dict(row,reused=True))
 for row in source['edits'][2:]:
  src=source['sources'][row['key']]
  path=oldedit/slug(src,row)
  assert path.is_file(),path
 print('validated',len(source['edits'][2:]),'room cuts')
def grade():
 return ['eq=saturation=.94:contrast=1.012:brightness=.002,noise=c0s=2.5:c0f=t+u','eq=saturation=.93:contrast=1.015:brightness=.004,noise=c0s=2.5:c0f=t+u']
def render(o):
 C=Cut()
 a,b=take('g1'),take('g3')
 ma=[];sub=[]
 def mark(n,at,photo,point,story):
  ma.append(dict(shot='st'+str(n),title='S1 · st'+str(n)+' · '+point,detail=story,t=frames(at)/24,chapter='s1',flag='pending',photoAt=photo))
 A0,A1,B0,B1=o['trim']
 ga,gb=o.get('grade',grade())
 for key,l,r,g,why in [(a,A0,A1,ga,'跑近崖边，蹬起踏剑；空中遇袭，崩岩封路。'),(b,B0,B1,gb,'穿过水帘避石，受阻侧擦，撑地后伸手够剑。')]:
  C.put(key,l,r,grade=g,comment=why)
 hole=C.edits[1]['start']/24;wake=C.total
 delta=wake-source['edits'][2]['start']/24
 print('water',hole,'wake',wake,'shift',delta,flush=True)
 for group,shift in [(o['beatsA'],-A0),(o['beatsB'],hole-B0)]:
  for n,at,ph,p,story in group:mark(n,max(0,at+shift),ph+shift,p,story)
 for l,r,words in o['subs']:sub.append([hole+l-B0,hole+r-B0,words])
 for piece in source['edits'][2:]:
  k=piece['key'];asset=source['sources'][k];C.files[k]=asset
  shifted=dict(piece,start=piece['start']+frames(delta),end=piece['end']+frames(delta))
  assert C.frame==shifted['start']
  C.edits.append(shifted);C.frame=shifted['end']
  old_piece=oldedit/slug(asset,piece);new_piece=stage/slug(asset,shifted)
  if not new_piece.exists():shutil.copy2(old_piece,new_piece)
  assert sha(new_piece)==sha(old_piece)
 for beat in source['marks']:
  if beat['t']>=source['edits'][2]['start']/24-.0001:
   ma.append(dict(beat,t=beat['t']+delta,photoAt=beat['photoAt']+delta))
 for l,r,x in source['subs'][2:]:sub.append([l+delta,r+delta,x])
 sub=[[round(l,3),round(r,3),words]for l,r,words in sub]
 assert len(sub)==38 and [r[2]for r in sub]==[r[2]for r in source['subs']]
 for row,nxt in zip(ma,ma[1:]+[{'t':C.total}]):assert row['t']<=row['photoAt']<nxt['t'],(row,nxt)
 assert len(ma)==len(set(i['shot']for i in ma))
 save(stage/'edl.json',dict(edits=C.edits,sources=C.files,fps=24,duration=C.total,marks=ma,subs=sub))
 write_caps(sub,stage/'zh.srt')
 if 'test'in sys.argv:return
 C.picture()
 C.sound()
 def use(tr,shift=0):
  C.track(tr['file'],tr['at']+shift,tr['source'],tr['duration'],tr['adjustment'],tuple(tr['fade']),points=tr['envelope'],speed=tr['speed'],manual=True,why=tr['why'])
 for row in sound['tracks'][6:]:use(row,delta)
 for row in o['foley']:
  k,at,i,d,db,fade,points,why=row
  f={'A':a,'B':b,'oldA':sound['tracks'][0]['file'],'oldB':sound['tracks'][2]['file'],'oldA2':sound['tracks'][1]['file']}.get(k,k)
  assert i>=0 and d>0 and i+d<=float(probe(root/f)['streams'][0]['duration'])+.04
  C.track(f,at,i,d,db,tuple(fade),points=points,why=why)
 rise=o['witch']-A0
 intro=rise+.52
 C.track(sound['tracks'][3]['file'],0,43.11,intro,o.get('score',-8.85),(.088,.72),manual=True,points=[(0,.45),(1.27,0),(3.0,1.2),(4.21,1.72),(intro-.65,0),(intro,-2)],why='《两崖之间》从脚步起弦，越崖处拉开')
 C.track('Pal98/3.AVI',rise-.48,o.get('source',12.89),hole-rise+.56,-12.19,(.52,.93),manual=True,points=[(0,-1),(2,-2.4),(5,-.5),(8,1.5),(hole-rise,1.32)],why='游戏原声接追兵和崩岩')
 C.track('Pal98/3.AVI',hole-.41,23.02,min(wake-hole-2.05,11.06),-32.7,(.48,.98),why='穿瀑后低音渐退，留出落石与梦外声')
 C.mix()
 ffcmd('-y','-i',stage/'picture.mp4','-i',stage/'mix.wav','-i',stage/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-c:a','aac','-b:a','256k','-ar',48000,'-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',movie)
 qc_edit.check(movie)
if __name__=='__main__':
 retained()
 if 'verify' not in sys.argv:render(read(t/'choice.json'))

