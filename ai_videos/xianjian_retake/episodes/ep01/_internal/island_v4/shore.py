from breezepublish import *
F=cut/'finish'
F.mkdir(exist_ok=True)
N=17607
screen=P/'ep03_ly45_finish'
def revised():
 q=rd(cut/'cues.json')
 q[52]=[309.25,311.05,'第二尊。']
 q[53]=[327.01,330.52,'才三尊……婶婶还等得起吗？']
 q[61]=[426.16,429.84,"五张灵符。先收着。"]
 q[68]=[504.12,507.58,'水底下……是石阶！']
 q[69]=[511.48,514.28,'再等一等，等它靠近些。']
 q[70]=[535.84,538.68,'水退了，路露出来了！']
 for j in range(45,71):
  q[j][2]=('（回忆）' if j in (45,57,62)else '（心声）')+q[j][2].replace('？ ','？')
 q[76][2]='（心声）先把白巾搭好，再问她。'
 q[80]=[597.27,599.81,'（心声）糟了，她一定是误会了。']
 q.sort()
 assert len(q)==109 and all(a<b<=c for (a,b,t),(c,_,_)in zip(q,q[1:]))
 save(F/'cues.json',q)
 captions('shore',q)
 (F/'shore.ass').write_text((W/'shore.ass').read_text('utf-8-sig').replace('YaHei,37,','YaHei,40,'),'utf-8-sig')
def picture():
 revised()
 last=getsource('ep1_s43_g2')
 run(['-threads',3,'-i',last,'-an','-vf','fps=24,tpad=stop_mode=clone:stop_duration=.1,trim=end_frame=504,setpts=PTS-STARTPTS,setsar=1'.replace('=.1','=0.1'),'-c:v','libx264','-crf',13,'-preset','veryfast','-threads',5,F/'last.mp4'])
 assert int(info(F/'last.mp4')[0]['nb_frames'])==504
 listing=(cut/'order.txt').read_text('utf8').splitlines()
 assert listing[-1].endswith("ep1_s43_g2.mp4'")
 listing[-1]="file '"+(F/'last.mp4').as_posix()+"'"
 (F/'order.txt').write_text('\n'.join(listing)+'\n','utf8')
 scene=getsource('ep1_s33_g1')
 edits=[
 (304,68,R/sequence[0]['keep']['path'],27,'crop=888:500:92:10'),
 (705,77,T/'head/live_0.mp4',705,'crop=978:550:158:44'),
 (4088,22,R/files['32_g1'],207,'crop=1040:586:122:104,eq=brightness=-0.078:saturation=0.67,colorbalance=rs=-0.043:bs=0.055:bm=0.061'),
 (4289,42,scene,0,'crop=754:424:64:2'),
 (4331,82,scene,42,'crop=936:526:338:0'),
 (7843,55,R/sequence[0]['keep']['path'],33,'crop=786:442:102:14,eq=brightness=0.041:saturation=0.76:contrast=0.93'),
 (9920,82,getsource('ep1_s36_g5'),9,'crop=570:320:320:84,unsharp=5:5:0.26:3:3:0'),
 (10381,132,getsource('ep1_s36_g5'),470,'crop=432:244:392:92,unsharp=5:5:0.32:3:3:0'),
 (14412,40,getsource('ep1_s39_g1'),169,'crop=634:356:188:310')]
 cmd=['-threads',4,'-f','concat','-safe',0,'-i','order.txt']
 vf='[0:v]setsar=1'
 for j,(start,count,path,offset,fx)in enumerate(edits,1):
  cmd+=['-threads',2,'-i',path]
  vf+=f',settb=1/24,setpts=N[b{j}];[{j}:v]fps=24,trim=start_frame={offset}:end_frame={offset+count},setpts=PTS-STARTPTS,{fx},scale=1280:720:flags=lanczos,format=yuv420p,setsar=1,settb=1/24,setpts=N+{start}[x{j}];'
  vf+=f"[b{j}][x{j}]overlay=eof_action=pass:repeatlast=0:enable='between(n,{start},{start+count-1})'"
 vf+=f',settb=1/24,setpts=N,subtitles=shore.ass,fade=in:0:10,fade=out:{N-21}:20,format=yuv420p[v]'
 save(F/'patches.json',[[a,b,rel(p),d,f,sha(p)]for a,b,p,d,f in edits])
 run([*cmd,'-an','-filter_complex',vf,'-map','[v]','-fps_mode','passthrough','-c:v','libx264','-threads',10,'-preset','veryfast','-crf',15,'-g',42,'-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-progress','render.txt','picture.mp4'],F)
 assert int(info(F/'picture.mp4')[0]['nb_frames'])==N,info(F/'picture.mp4')
 print('picture ready',N,flush=True)
if __name__=='__main__':picture()

