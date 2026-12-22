from innbase import *
from montage import slug
import editing,screen,qc_edit
from editing import Cut,ffcmd,frames,write_caps,SR
def setup(n):
 st=d/('edit'+str(n));st.mkdir(exist_ok=True)
 for lib in editing,screen,qc_edit:
  lib.stage=st;lib.work=t
 return st
def finish(st,C,ma,sub,movie):
 for row,nxt in zip(ma,ma[1:]+[{'t':C.total}]):assert row['t']<=row['photoAt']<nxt['t'],(row,nxt)
 assert len(ma)==len(set(i['shot']for i in ma))
 save(st/'edl.json',dict(edits=C.edits,sources=C.files,fps=24,duration=C.total,marks=ma,subs=sub))
 write_caps(sub,st/'zh.srt')
 print('picture',C.total,stamp(),flush=True)
 C.picture()
 C.mix()
 ffcmd('-y','-i',st/'picture.mp4','-i',st/'mix.wav','-i',st/'zh.srt','-map','0:v','-map','1:a','-map','2:s','-c:v','copy','-bsf:v','setts=pts=round(PTS/1000)*1000:dts=round(DTS/1000)*1000:duration=1000','-c:a','aac','-b:a','256k','-ar',48000,'-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',movie)
 qc_edit.check(movie)
name1='s1_pulse_cut';name2='s2_inn_cut'

