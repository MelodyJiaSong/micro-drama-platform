"""第一集配音版故事板。按原长重新套印字幕与时间锚点，不写前一版。"""
from reels import *
import screen
sound=V/'soundtrack_G.m4a';bind=E/'cue/_internal/v3/mixG/binding.json'
C=E/'cue/_internal/v3';qc=V/'qc'
home=P/'board_voiced'
home.mkdir(exist_ok=True,parents=True)
def music():
 s=get(bind)
 assert s['files'][rel(sound)]==sha(sound)=='fb5e6f75cf5bd63239372e739a913133f7847280599bc941980ca3ec97961f2c'
 assert s['voices']==207 and s['sampleCount']==total*2000
 assert sha(C/'studio4/review.json')==s['positions']
 assert sha(V/'dialogueH.ass')=='7e21ed33e0431e33b07bc79f1c3819dc8aee1ccff0e26e8aabf14bd80db02d28'
 assert get(C/'qc/dub_G/scribe.json')['source_sha256']==sha(sound)
 return sound
def boardH():
 score=music()
 seq=get(V/'selection.json');ver=get(V/'timelineH.json')
 assert len(ver)==len(seq)==215 and len(set(r['sha256']for r in seq))==215
 old=get(qc/'board-E-reel.json');assert old['selected']==sha(V/'selection.json')
 report=qc/'board-G-reel.json';out=home/'board.mp4'
 if report.exists():
  assert sha(out)==get(report)['record']['sha256']
  print('已封存');return
 scan=[]
 for r,x in zip(seq,ver):
  p=R/r['source'];assert r['sha256']==sha(p)and r['frame']==x['frame']and r['length']==x['frames']
  with Image.open(p)as z:
   assert min(z.size)>=925 and list(z.size)==r['size'];z.verify()
  scan.append([r['n'],r['sid'],r['frame'],r['length'],r['sha256']])
 table=V/'screening.ffconcat'
 assert sha(table).startswith('ca18295947')
 inpts=[l for l in table.read_text('utf8').splitlines()if l.startswith('file ')]
 assert len(inpts)==len(seq)+1
 assert all((R/r['source']).as_posix()==line[6:-1]for r,line in zip(seq,inpts))
 filt=f'scale=1920:1080:flags=lanczos:out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,fps=24,ass=dialogueH.ass,fade=t=in:s=0:n=12,fade=t=out:s={total-24}:n=24'
 print('画面与配音源通过',flush=True)
 assert not out.exists()
 screen.finish(out,['-f','concat','-safe','0','-i',str(table),'-vf',filt],total,audiofile=score,q=15)
 account=check(out,total,True,full=True);a=streamdigest(out,'a')
 assert a==streamdigest(score,'a')
 dump(report,dict(record=account,shotSchedule=scan,timeline=sha(V/'timelineH.json'),score=sha(score),speech=sha(bind),ass=sha(V/'dialogueH.ass'),selections=sha(V/'selection.json'),digest_a=a,digest_v=streamdigest(out,'v')))
 print('有声故事板',account,flush=True)
def duo():
 main=home/'board.mp4';alt=home/'white.mp4';combo=home/'pair.mp4';fold=combo.with_suffix('.stage.mp4')
 test=get(qc/'board-G-reel.json')
 assert sha(main)==test['record']['sha256'] and sha(sound)==test['score']
 geo=gray()
 assert sha(geo)==get(qc/'board-pair.json')['sources'][1]['sha256']
 if not alt.exists():os.link(geo,alt)
 assert sha(alt)==sha(geo)
 rec=check(alt,total,False)
 if (qc/'board-G-pair.json').is_file():
  assert sha(combo)==get(qc/'board-G-pair.json')['result']['sha256'];return
 assert not combo.exists()
 ff('-threads','3','-i',main,'-threads','3','-i',alt,'-filter_complex_threads','3','-filter_complex','[0:v][1:v]hstack=inputs=2:shortest=1[v]','-map','[v]','-map','0:a:0','-c:a','copy',*base_opts,'-preset','veryfast','-crf','15','-threads','9','-g','48',fold)
 x=check(fold,total,width=3840,full=True)
 assert streamdigest(fold,'a')==test['digest_a']
 fold.replace(combo);x['file']=rel(combo)
 dump(qc/'board-G-pair.json',dict(sources=[test['record'],rec],result=x,mode='同帧对看 · 首轮空间白模与新声剪'))
 print(x)
if __name__=='__main__':
 if 'board'in sys.argv:boardH()
 if 'duo'in sys.argv:duo()
