from sound import *
from encode_delta import patches,corrected
from porch import base,src,patch,ranges,track
import sys,shutil,os
sys.path.insert(0,str(R))
from tools.production_checklist import ProductionChecklist
D=E.parents[1]
def rel(p):return p.relative_to(R).as_posix()
def validate_scope():
 review=R/'.audit/adhoc_agents/2026-12-24/inn046/spawns/viewer046/output.md'
 confirmation=E/'_internal/ep01_720_review/release_720/confirmation.json'
 history=rd(confirmation)
 assert sha(R/history['review']['path'])==history['review']['sha256']
 assert sha(E/'story.json')==rd(I/'angles/porch/ready.json')['inputs'][rel(E/'story.json')]
 assert sha(base)==rd(C/'post.json')['video']
 assert sha(W/'mix.wav')==rd(W/'mix.json')['master']
 assert sha(V)==rd(W/'mix.json')['prior']
 assert sha(src)==rd(I/'angles/native/edit.json')['sources'][-2][-1]
 report=review.read_text('utf-8-sig')
 pics=[W/p for p in ['sequence.jpg','sample.jpg','fix4696.jpg','fix5294.jpg']]+[C/'one.srt']
 assert all(sha(p) in report for p in pics) and '指定范围通过' in report
 scope=W/'scope.json'
 save(scope,dict(instruction='ep1 剪辑好的片子有几个问题，第一，“鬼婆” 和第一段背景音乐要同一时间出来， 第二，几个苗族人的声音，请用seedance原片声音，如果需要补，也用seedance出来的音色来补。 第三，酒剑仙一开始背后是门，后来又是柱子，请consistent，修复好，需要重新出片就重出。',choice='00:38.33 婶婶反问的“鬼婆？”',purpose='仅对第一集已有片段做本机后期修订，原版720p、24fps、8319帧。保持全部切点、表演和台词。未授权锁片或发布。',frames=ranges,visual='初见及走近时门板上有门环，原合成仅处理后续讨酒。沿用同期表演和原景别，跟踪同场圆柱与递酒镜头石座，近景调整柱面明暗。全幅1280×720，未放大裁切。',audio='原版在露脸时入乐并用了八句替配。对齐反问字头，三位客人的十一句按对应原片逐句比对。沿用既有整集听审与本轮具体指示，未对新版作用户验收。'))
 c=ProductionChecklist()
 ref=[review,*pics]
 assert sha(D/'production_checklist.json').startswith('c78e98afb89f')
 prev=W/'previous';prev.mkdir(exist_ok=True)
 for n in ['production_checklist.json','production_checklist.md']:
  if not (prev/n).exists():shutil.copy2(D/n,prev/n)
 assert sha(prev/'production_checklist.json')==sha(D/'production_checklist.json')
 c.bind(D,[rel(f) for f in [scope,E/'story.json',C/'one.ass',W/'porch.py',W/'sound.py',W/'mix.json',W/'mix.wav',base,src,V,confirmation,*ref]])
 def mark(k,n,items,by='Codex · EP01 后期修订'):
  c.complete(D,k,[rel(f) for f in items],by,n)
 mark('vision','保留梦醒与姑侄玩笑，按指定反问入乐。',[scope,D/'README.md'])
 mark('story','对白和情节次序未改，给酒引出学剑。',[review,E/'story.json'])
 mark('dialogue','全片字幕未改，八句同步声已回听。',[C/'one.srt',W/'mix.json'])
 mark('audience','本轮完整对白与门口关键帧独立审查通过，保留坐姿高度观察项。',[review,*pics],'独立 Codex viewer046')
 mark('truth','右侧柱与石座有同场素材依据，门口支撑关系见关键帧。',[review,W/'sequence.jpg'])
 mark('filming','原机位和全部剪辑点保留，跟踪合成只改局部背景。',[W/'porch.py',W/'sample.jpg'])
 mark('assets','沿用本剧已提供素材，仅限第一集内部剪辑，三名客人按原片比对。',[confirmation,W/'mix.json'])
 mark('audio','沿用已听审整集及本次指定的原片与反问入乐，不增加对白。未对本次成品锁片。',[scope,confirmation,R/history['review']['path']],'用户既有听审与本轮修改指示')
 mark('release','仅授权现有第一集内部修订，规格沿用，无生成提交。',[scope,confirmation],'用户指示，Codex 核对')
 c.gate(E)
 shutil.copy2(D/'production_checklist.json',W/'approved.json')
 print('gate OK',flush=True)
def export():
 assert sha(D/'production_checklist.json')==sha(W/'approved.json')
 ProductionChecklist().gate(E)
 raw=W/'patches.yuv'
 cap=cv2.VideoCapture(str(base));m=[]
 with raw.open('wb') as f:
  for l,r in ranges:
   cap.set(1,l)
   views=patches(base,l,r)
   for k in range(l,r):
    ok,z=cap.read();assert ok
    if k<5000:m.append([k,*track(z)[:,2].tolist()])
    v=patch(z.copy(),k)
    value=corrected(next(views),z,v)
    f.write(value)
 cap.release()
 save(W/'tracking.json',m)
 assert raw.stat().st_size==sum(b-a for a,b in ranges)*720*380*3//2
 # Overlay only the rightmost 380 pixels. Reapply the original typeset captions on the inserts.
 pts='if(lt(N,26),N+4566,if(lt(N,77),N+4620,N+5139))'
 vf=f"[1:v]settb=1/24,setpts='{pts}',pad=1280:720:900:0,subtitles=one.ass,crop=380:720:900:0,format=yuv420p[b];[0:v]settb=1/24,setpts=N[a];[a][b]overlay=900:0:eof_action=pass:repeatlast=0:enable='between(n,4566,4591)+between(n,4646,4696)+between(n,5216,5372)'[v]"
 shutil.copy2(C/'one.ass',W/'one.ass')
 # Last overlay frame is held for one frame by duplicating the framesync terminator.
 with raw.open('ab') as f:f.write(value)
 subprocess.run(['ffmpeg','-y','-v','error','-nostdin','-threads','5','-i',str(V),'-f','rawvideo','-pix_fmt','yuv420p','-s','380x720','-r','24','-i',str(raw),'-i','mix.wav','-filter_complex_threads','4','-filter_complex',vf,'-map','[v]','-map','2:a','-af','alimiter=limit=0.733:level=false:attack=5:release=88:latency=1,apad,atrim=end_sample=16638000,asetpts=N/SR/TB','-c:a','aac','-b:a','288k','-c:v','libx264','-threads:v','10','-preset','veryfast','-crf','11','-g','48','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-pix_fmt','yuv420p','-movflags','+faststart','-progress','render.log','review.mp4'],cwd=W,check=True)
 print('exported',sha(W/'review.mp4'))
 raw.unlink()
if __name__=='__main__':
 if not (W/'approved.json').exists():validate_scope()
 export()
