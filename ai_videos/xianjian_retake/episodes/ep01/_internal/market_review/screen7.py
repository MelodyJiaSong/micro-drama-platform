from assemble7 import *
def workprint():
 d=read(cut/'decode.json');movie=cut/'market.mp4'
 assert d['sha']==sha(movie) and d['timing']==sha(cut/'edl.json')
 tag='river_film_'+d['sha'][:14];seq=read(cut/'edl.json');m=seq['items']
 p=cut/tag;p.mkdir(exist_ok=True);cap=cv2.VideoCapture(str(movie))
 refs=[]
 for i,r in enumerate(m):
  timeset=[r['photoAt']]
  if r['end']-r['t']>2.9:timeset.append(r['end']-.34)
  if r['end']-r['t']>6:timeset.insert(1,(r['photoAt']+r['end'])*.5)
  for ix,t in enumerate(timeset):
   cap.set(1,round(t*24));ok,img=cap.read();assert ok
   dest=p/('%03d.jpg'%len(refs));cv2.imwrite(str(dest),cv2.resize(img,(582,328),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_JPEG_QUALITY,95])
   refs.append(('%s.%d  %03.1f'%(r['shot'],ix+1,t),dest))
 cap.release()
 shots=panel(refs,p/'inspect_',253,142,5,30)
 brief='你是本次唯一独立观众。请按编号审阅从成片抽出的顺序关键帧和附带字幕。限看这些证据，不声称听过声音或看过连续动作，不调用工具。上集结尾伙计在门口被婶婶叫回客栈。本集从灶间的差事到河边的决定。留意人物对话方向、服装及钱、物件交接、出入空间、情绪推进，结合可见画面和字幕说清楚是否看得懂，是否愿意往下看。若有确证必改项列出时间和依据，不足判断之处区分列出。请以通过或不通过开头，限350字。\n'
 brief+='\n'.join('%.2f-%.2f %s %s %s'%(v['a'],v['b'],v['key'][4:],v['speaker'],v['text']) for v in seq['cues'])
 ask(tag,brief,shots);r=read(work/(tag+'.json'));assert sha(root/r['evidence'])==r['source']
 for fl,h in read(root/r['evidence'])['refs'].items():assert sha(root/fl)==h
 save(cut/'screen.json',dict(movie=sha(movie),result=r,refs=[rel(f)for f in shots]))
def check_audio():
 d=read(cut/'decode.json');movie=cut/'market.mp4';assert sha(movie)==d['sha']
 seq=read(cut/'edl.json')
 o=dict(cues=[dict(chapter=keyn(v['key']),who=v['speaker'],text=v['text'])for v in seq['cues']],chapters=seq['chapters'],duration=seq['frames']/24)
 trans(2,o,movie,'final')
if __name__=='__main__':
 if 'audio'in sys.argv:check_audio()
 else:workprint()
