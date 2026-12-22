from encode import *
# Review only. The two colour-coded strips do not enter reference uploads.
def pair(tag,a,b,offset):
 oldclip=w.parent/'flight_real/natural'/('A.mp4' if a<468 else 'B.mp4')
 fresh=dest/oldclip.name
 n=(b-a)*2
 begin=a if a<468 else a-468
 f="fps=24,trim=start_frame=%s:end_frame=%s,setpts=2*(PTS-STARTPTS),tpad=stop=3:stop_mode=clone,fps=24,trim=end_frame=%s,crop=844:720:%d:0,pad=844:800:0:80:0x141e28"%(begin,begin+b-a,n,offset)
 l="drawtext=fontfile='C\\:/Windows/Fonts/msyh.ttc':fontsize=32:y=19:x=33:fontcolor=0xdce4ed:text="
 r=l.replace('0xdce4ed','0x9ce9cb')
 subj='摆臂与蹬地' if a==0 else '撑地与够剑'
 cmd=f"[0:v]{f},{l}'上一版    /    {subj}'[a];[1:v]{f},{r}'新版    /    {subj}'[b];[a][b]hstack=inputs=2,drawbox=x=841:y=0:w=6:h=ih:color=0x141e28:t=fill,format=yuv420p[v]"
 fp=dest/(tag+'.mp4')
 ff('-i',oldclip,'-i',fresh,'-filter_complex',cmd,'-map','[v]','-an','-c:v','libx264','-threads',5,'-preset','veryfast','-crf',16,'-movflags','+faststart',fp)
 v=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,avg_frame_rate','-of','json',str(fp)]))['streams']
 assert len(v)==1 and int(v[0]['nb_frames'])==n and v[0]['avg_frame_rate']=='24/1',v
 for i,when in enumerate(([.47,3.02,4.83]if a==0 else [1.55,3.12,8.88])):
  ff('-ss',when,'-i',fp,'-vf','scale=920:-2','-frames:v',1,'-q:v',3,w/(tag+str(i)+'.jpg'))
 print(tag,n)
if __name__=='__main__':
 pair('stride',0,75,318)
 pair('brace',712,827,327)

