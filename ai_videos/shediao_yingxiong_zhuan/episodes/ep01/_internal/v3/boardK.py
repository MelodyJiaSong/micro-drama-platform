"""第一集精剪故事板。逐幅原图在全长时间线上独立切换。保留前版和同一场镜内的动作插页。"""
from masterK import *
import screen
import json
import hashlib
qc=V/'qc'
home=title('board');home.mkdir(exist_ok=True,parents=True)
cuts={
'c13':[(0,None,'扶稳惜弱'),(42,'pulseK','话停下来，手指搭上脉门')],
'c25':[(0,None,'郭家灯下接过短剑'),(53,'lettersK','她看到的是楊康二字')],
'c26':[(0,'keepK','隔着剑鞘把这份托付抱在怀里')],
'e06':[(0,'e06K','柳下的手，和上一镜同一片月光')],
'f20':[(0,'invertK','掌心把空碗慢慢转过来'),(38,None,'碗沿落桌'),(56,'silenceK','收手。空椅留在桌边')],
'a16':[(0,None,'啸天咬住话尾'),(50,'a16cut2','曲三回头打断')],
'a27':[(0,'a27','同一夜的细月，先看泥上的黄麂踪迹')],
'b07':[(0,'bridgeJ','先在远桥见到蓑衣'),(22,None,'门前已经是同一人')],
'c14':[(0,'c14','暮雪压窗，席上报喜'),(64,'gladK','铁心缓过神来')],
'd04':[(0,'d042','白帽公子开价，盔甲只作前景')],
'd32':[(0,'d32','两腕之间绳股绷断')],
'd33':[(0,'d33open2','同时握杆'),(18,'d33','从兵丁手中夺下'),(32,None,'横扫退敌')],
'd34':[(0,None,'惜弱回头'),(39,'d34li2','李萍回喊')],
'e19':[(0,'e19','先辨惜弱和押送她的官兵'),(42,None,'揭出拦路的蒙面骑队')],
'f19':[(0,None,'惜弱摸花，望着门外'),(52,'f19chair2','视线落向空椅子')]
}
def screen_path(row):
 p=R/row['source']
 if row['size']==[1672,941]:return p
 assert row['size']==[1671,941]
 # Match a one-column encoder input difference before concat to avoid resetting fades and subtitle time.
 root=V/'alignmentK';root.mkdir(exist_ok=True)
 dest=root/(row['edition']+'.png')
 args=['ffmpeg','-nostdin','-loglevel','error','-threads','1','-i',str(p),'-filter_threads','1','-vf','format=gbrp,pad=1672:941:0:0,fillborders=right=1:mode=smear,format=rgb24','-frames:v','1','-threads','1',str(dest)]
 conf=dest.with_suffix('.json')
 if not dest.exists():
  import subprocess
  subprocess.run(args,check=True)
  dump(conf,dict(args=args,source=sha(p),videoInput=sha(dest)))
 assert get(conf)['source']==sha(p) and get(conf)['videoInput']==sha(dest)
 with Image.open(dest)as out,Image.open(p)as im:
  assert out.size==(1672,941) and out.crop((0,0,1671,941)).tobytes()==im.convert('RGB').tobytes()
 return dest
def prepare():
 old=get(V/'selection.json');assert len(cue)==len(old)==215
 new=[];main=[];extra=[]
 for q,row in zip(cue,old,strict=True):
  k=q['sid'];assert row['sid']==k and row['frame']==q['frame'] and q['frames']==row['length']
  ops=cuts.get(k,[(0,None,'')])
  assert ops[0][0]==0
  choice=[]
  for i,(t,pick,label)in enumerate(ops):
   tail=ops[i+1][0]if i+1<len(ops)else row['length']
   n=tail-t
   assert n>=12
   path=R/row['source']if not pick else V/'new_stills'/pick/'take.png'
   h=sha(path)
   if pick:
    job=get(path.with_suffix('.json'));assert job['instruction']==sha(path.with_suffix('.txt'))
    assert all(sha(R/p)==g for p,g in job['sources'].items())
    extra.append(pick)
   else:assert h==row['sha256']
   with Image.open(path)as im:
    size=list(im.size);im.verify()
    assert size in ([1671,941],[1672,941]),(k,size)
   part=dict(row,frame=q['frame']+t,length=n,source=rel(path),sha256=h,size=size,beat=i+1,moment=label,edition=pick or 'G',previous=row['source'])
   if pick:part['take']=pick
   choice.append(part);new.append(part)
  sel=choice[1]if k=='b07'else choice[0]
  main.append(dict(sel,frame=q['frame'],length=q['frames'],beats=choice))
 assert len(extra)==len(set(extra))==18 and len(set(x['sha256']for x in new))==len(new)
 pos=0;table=['ffconcat version 1.0']
 for r in new+[new[-1]]:
  if pos<total:
   assert r['frame']==pos;pos+=r['length']
  table.extend(["file '"+screen_path(r).as_posix()+"'",'option framerate 24','duration %.8f'%(r['length']/24)])
 assert pos==total
 for name,doc in [('selectionK',main),('cardsK',new)]:
  p=V/(name+'.json')
  if p.exists():assert get(p)==doc
  else:dump(p,doc)
 ff=V/'screeningK.ffconcat'
 write(ff,'\n'.join(table)+'\n')
 print(len(main),'镜',len(new),'幅，补拍',len(extra),pos,'帧',sha(ff),flush=True)
 return main,new,ff
def board():
 score=deliver_audio();main,new,ff=prepare()
 report=qc/'board-K-reel.json';path=fp('board')
 stamp=dict(timeline=sha(V/'timelineJ.json'),selections=sha(V/'selectionK.json'),cards=sha(V/'cardsK.json'),videoSchedule=sha(ff),score=sha(score),speech=sha(E/'cue/_internal/v3/mixJ/binding.json'),ass=sha(V/'dialogueJ.ass'),maker=sha(Path(__file__)))
 if report.exists():
  doc=get(report)
  assert doc['stamp']==stamp and doc['record']['sha256']==sha(path)
  return
 assert not path.exists()
 filt=f'scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,fps=24,ass=dialogueJ.ass,fade=t=in:s=0:n=12,fade=t=out:s={total-24}:n=24'
 screen.finish(path,['-f','concat','-safe','0','-i',str(ff),'-vf',filt],total,audiofile=score,q=15)
 account=check(path,total,True,full=True);a=streamdigest(path,'a')
 assert a==streamdigest(score,'a')
 dump(report,dict(record=account,stamp=stamp,score=sha(score),digest_a=a,digest_v=streamdigest(path,'v'),shotSchedule=[[r['n'],r['sid'],r['frame'],r['length'],r['sha256']]for r in new]))
 print('精剪有声故事板',account,flush=True)
def duo():
 main=home/'board.mp4';alt=home/'white.mp4';combo=home/'pair.mp4';fold=combo.with_suffix('.stage.mp4')
 test=get(qc/'board-K-reel.json')
 assert sha(main)==test['record']['sha256'] and sha(sound)==test['score']
 geo=fullWhite()
 assert sha(geo)==get(V/'clipsM/reel.json')['sha256']
 if not alt.exists():os.link(geo,alt)
 assert sha(alt)==sha(geo)
 rec=check(alt,total,False)
 if (qc/'board-K-pair.json').is_file():
  assert sha(combo)==get(qc/'board-K-pair.json')['result']['sha256'];return
 assert not combo.exists()
 ff('-threads','3','-i',main,'-threads','3','-i',alt,'-filter_complex_threads','3','-filter_complex','[0:v][1:v]hstack=inputs=2:shortest=1[v]','-map','[v]','-map','0:a:0','-c:a','copy',*base_opts,'-preset','veryfast','-crf','15','-threads','9','-g','48',fold)
 x=check(fold,total,width=3840,full=True)
 assert streamdigest(fold,'a')==test['digest_a']
 fold.replace(combo);x['file']=rel(combo)
 dump(qc/'board-K-pair.json',dict(sources=[test['record'],rec],result=x,mode='同帧对看 · 同位机位白模与精剪'))
 print(x)

if __name__=='__main__':
 sound=deliver_audio()
 if 'board'in sys.argv:board()
 if 'duo'in sys.argv:duo()
