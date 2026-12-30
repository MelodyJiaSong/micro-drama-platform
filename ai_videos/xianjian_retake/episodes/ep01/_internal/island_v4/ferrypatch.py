from innscore import *
F0,F1=8717,8838
q2=rd(two/'preview.json')
oldmov=Q/'02.mp4'
cool='eq=brightness=-0.082:saturation=0.75:contrast=0.91,colorbalance=rs=-0.027:bs=0.034:bm=0.045:rm=-0.042'
pieces=[('27_st9',0,45,'null','s27','包好破天锤'),
 ('18_g3',87,181,'crop=768:432:512:47,eq=contrast=0.93:saturation=0.65:brightness=0.033','s27','想起水生叔说过的话'),
 ('27_st9',63,96,'null','s27','提起包袱就走'),
 ('29_g1',29,76,"crop=562:316:'min(130,14+2.8*n)':0,eq=brightness=-0.023:saturation=0.84",'s29','穿过街巷'),
 ('18_g3',578,624,'crop=986:554:256:106,eq=brightness=-0.12:saturation=0.47:contrast=0.89,colorbalance=rs=-0.07:bs=0.066:bm=0.079:rm=-0.081','s29','渡口有两位船家'),
 ('30_g1',0,37,'crop=722:406:0:224,'+cool,'s30','浪拍栈桥'),
 ('30_g1',176,254,'crop=1024:576:256:0,'+cool,'s30','先求水生叔'),
 ('30_g1',254,312,cool,'s30','风太大，没人敢走')]
lengths=[p[2]-p[1]for p in pieces]
starts=np.cumsum([0]+lengths).tolist()
nr=starts[-1];frames=9261+nr-(F1-F0)
def lines2():
 j=starts[1]/24-87/24;h=starts[6]/24-176/24
 return [[j+3.83,j+5.9,'（回忆）东边的仙灵岛上，真的有仙女！'],[j+5.91,j+7.38,'我亲眼看见的！'],[h+7.818,h+8.615,'水生叔！'],[h+8.62,h+10.78,'救人如救火，带我上仙灵岛吧！'],[h+11.01,h+12.98,'风浪这么大，你不要命了！']]
def picture2():
 assert sha(oldmov).startswith('ad08cd5164e')
 captions('ferryfolks',lines2())
 (Y/'patch.ass').write_text((W/'ferryfolks.ass').read_text('utf-8-sig').replace('YaHei,37,','YaHei,40,'),'utf-8-sig')
 cmd=[];vf=''
 for i,(k,l,r,fx,ch,ti)in enumerate(pieces):
  cmd+=['-threads','2','-i',cam(k)]
  vf+=f'[{i}:v]trim=start_frame={l}:end_frame={r},settb=1/24,setpts=N,{fx},scale=1280:720:flags=lanczos,setsar=1,format=yuv420p,settb=1/24,setpts=N[z{i}];'
 vf+=''.join(f'[z{i}]' for i in range(len(pieces)))+f'concat=n={len(pieces)}:v=1:a=0,settb=1/24,setpts=N,subtitles=patch.ass,format=yuv420p[v]'
 run([*cmd,'-filter_complex',vf,'-map','[v]','-an','-c:v','libx264','-r','24','-threads',9,'-preset','medium','-crf','14','-g','42','-pix_fmt','yuv420p','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','insert.mp4'],Y)
 run(['-i',oldmov,'-map','0:v','-c:v','copy','-frames:v',F0,'prefix.mp4'],Y)
 run(['-ss',F1/24,'-i',oldmov,'-map','0:v','-c:v','copy','suffix.mp4'],Y)
 names=['prefix.mp4','insert.mp4','suffix.mp4']
 counts=[int(info(Y/f)[0]['nb_frames'])for f in names];print(counts,nr,frames,flush=True)
 assert counts==[F0,nr,9261-F1]
 (Y/'list.ffconcat').write_text(''.join(f"file '{f}'\nduration {q/24:.9f}\n"for q,f in zip(counts,names)),'utf8')
 run(['-f','concat','-safe',0,'-i','list.ffconcat','-map','0:v','-c:v','copy','02pic.mp4'],Y)
 assert int(info(Y/'02pic.mp4')[0]['nb_frames'])==frames
 sample([('new',Y/'insert.mp4',[t+v for t,d in zip(starts,lengths) for v in [2,d//2,d-3]])],'newpass',258,cols=3)
if __name__=='__main__':picture2()
