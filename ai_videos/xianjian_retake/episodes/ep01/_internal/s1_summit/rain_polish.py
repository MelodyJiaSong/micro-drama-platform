from rain_tools import *
for f in ['zh.srt','edl.json','s1_storm_cut.mp4','mix.wav','mix.json','qc.json','qc.log']:
 dst=work/'v1'/f;dst.parent.mkdir(exist_ok=True)
 if not dst.exists():shutil.copy2(stage/f,dst)
def fix(n,a,b):
 p=work/(n+'.inc');s=p.read_text('utf8')
 if b in s:return
 assert s.count(a)==1,(n,a)
 p.write_text(s.replace(a,b),encoding='utf8')
fix('chase',"length=1.4,grade=light)","length=1.4,zoom=1.13,pan=.24,tilt=.69,grade=light+push(34,.158,.38,.61))")
fix('repair',"zoom=1.47,pan=.01,tilt=.56,grade=bed)","zoom=1.6,pan=.035,tilt=.68,grade=bed+push(51,.083,.65,.90))")
fix('repair',"zoom=1.14,grade=bed,pan=.43,tilt=.9)","zoom=1.61,grade=bed,pan=.41,tilt=.90)")
fix('kerchief',"脚步从床前走向门。',grade=bed)","脚步从床前走向门。',grade=bed+push(122,.087,.49,.65))")
p=orig/'rain_assemble.py';s=p.read_text('utf8')
if 'x[0]+.84'not in s:s=s.replace("write_caps(cues,stage/'zh.srt')","for x,y in zip(cues,cues[1:]+[[C.total]]):x[1]=max(x[1],round(min(y[0]-.05,x[0]+.84),3))\nwrite_caps(cues,stage/'zh.srt')")
p.write_text(s,encoding='utf8')

