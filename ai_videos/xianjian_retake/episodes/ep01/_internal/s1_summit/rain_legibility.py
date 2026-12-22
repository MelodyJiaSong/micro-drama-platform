from rain_tools import *
ed=read(stage/'edl.json')
video=stage/'s1_storm_cut.mp4'
new=stage/'subcheck.mp4'
for c,n in zip(ed['subs'],ed['subs'][1:]+[[ed['duration']]]):
 if c[1]-c[0]<.86:
  c[1]=round(min(n[0]-.067,c[0]+.86),3)
assert all(c[1]-c[0]>=.68 for c in ed['subs'])
srt=stage/'retimed.srt'
write_caps(ed['subs'],srt)
ffcmd('-y','-i',video,'-i',srt,'-map','0:v','-map','0:a','-map','1:s','-c:v','copy','-c:a','copy','-c:s','mov_text','-metadata:s:s:0','language=zho','-metadata:s:s:0','title=简体中文','-disposition:s:0','0','-movflags','+faststart',new)
def streams(f):
 return ffcmd('-i',f,'-map','0:v','-map','0:a','-c','copy','-f','streamhash','-hash','sha256','-')
assert streams(new)==streams(video)
if not (stage/'first.mp4').exists():shutil.copy2(video,stage/'first.mp4')
srt.replace(stage/'zh.srt');new.replace(video)
save(stage/'edl.json',ed)
print('timings',sha(video),flush=True)

