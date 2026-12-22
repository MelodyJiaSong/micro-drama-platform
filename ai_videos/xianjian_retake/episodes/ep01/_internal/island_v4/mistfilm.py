from proof import *
def create():
 o=Film(a);story=rd(m/'preview.json');src=R/story['video']
 names="""lotusmaze leafboard fork mazestart guard mazeleaf leafturn fork guard flower mazepost flower p24 fork mazeleaf leafboard mazestart guard leafride guard lotusmaze mazepost mercy mercy mercy p24 fork mazepost guard mazeleaf leafturn guard p12 lotusmaze fork p16 mazestart guard p25 mazeleaf fork mazepost leafboard mercy p24 lotusmaze mazepost mazeleaf leafride fork road road""".split()
 assert len(names)==len(story['items'])
 chosen={1:(1.3,.17,.83),4:(1.24,.5,.41),7:(1.11,.16,.5),8:(1.38,.58,.2),9:(1.43,.06,.6),11:(1.72,.09,.56),12:(1.38,.47,.6),13:(1.11,.7,.44),14:(1.29,.24,.97),15:(1.47,.73,.72),16:(1.23,.56,.47),17:(1.23,.61,.16),19:(1.51,.56,.29),20:(1.24,.64,.4),22:(1.92,.4,.87),23:(1.27,.52,.1),24:(1,.4,.5),25:(1.64,.34,.69),26:(1.32,.58,.9),27:(1.25,.33,.39),28:(1.42,.52,.5),29:(1.22,.83,.39),30:(1.2,.6,.73),31:(1.74,.49,.47),32:(1.9,.02,.6),33:(1.39,.43,.28),34:(1.4,.21,.65),35:(1.25,.49,.49),36:(1.42,.83,.12),37:(1.24,.53,.24),38:(1.46,.08,.47),40:(1.14,.46,.77),42:(1.4,.57,.84),43:(1.16,.47,.5),44:(1.15,.38,.47),45:(1.06,.76,.6),46:(1.25,.33,.39),47:(1.25,.28,.58),48:(1.16,.48,.63),49:(1.08,.59,.3),50:(1.38,.25,.93),51:(1,.5,.48)}
 for j,(k,x)in enumerate(zip(names,story['items'])):
  if not o.ch or o.ch[-1]['id']!=x['chapter']:o.chapter(x['chapter'],x['title'])
  path=mist(k)if k in ('flower','guard','fork','mercy','road')else img(k)
  assert abs(o.t-x['t'])<.01
  o.add(x['title']+' · '+str(j+1),path,x['end']-x['t'],crop=chosen.get(j,(1,.5,.5)),blend=10 if j in [4,5,7,9,12,13,16,18,20,22,24,25,27,29,33,35,39,41,43,44,45,49,50,51]else 3,desc=x['detail'])
 wr(o.o/'edits.json',dict(sources={p:sha(p)for p in {q['path']for q in o.shots}|{rel(src)}},chapters=o.ch,shots=o.shots,route=sha(m/'_internal/route.json')if(m/'_internal/route.json').exists()else sha(src)))
 o.video()
 mov=a/('lotus_'+sha(o.o/'edits.json')[:10]+'.mp4')
 subprocess.run(['ffmpeg','-y','-v','error','-i',o.o/'picture.mp4','-i',src,'-filter_complex','[1:v]split[base][in];[in]crop=960:600:160:46,scale=288:180:flags=neighbor,pad=292:184:2:2:0xbdd1b7[game];[0:v]crop=1280:600:0:60[hero];[base][hero]overlay=0:46[main];[main][game]overlay=W-w-16:62[v]','-map','[v]','-map','1:a','-c:a','copy','-threads','6','-c:v','libx264','-crf','16','-preset','veryfast','-g','48','-movflags','+faststart',mov],check=True)
 publish(a,mov,'回头是岸 · 六座石像','ep04',o.items,o.ch,'迷宫独立成集 · 主画面为场景与道具分镜，右上角同步实机，底部是拟拍动作与心思。',['在同一朵莲蓬上吃了第二回亏，逍遥开始记石柱和回程的叶子。观音像是指路的题眼，不能砸。','六锤后没有捷径。还要回到第一次经过的圆台。画面用来审空间与节奏，挥锤和脚步看右上角。','音乐为游戏 077 与媒体服务改编版。'],[('迷宫实录',m),('剑战白模',w)])
if __name__=='__main__':create()
