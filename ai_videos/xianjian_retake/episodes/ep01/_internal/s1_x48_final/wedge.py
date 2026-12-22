from editing import *
f=work/'assemble.py'
t=f.read_text('utf8').replace("C.put('g4',8.083,20,grade=bedroom", """C.put('g4',8.083,19.08333,grade=bedroom""").replace("mark(2,wake,", """C.put('g8',9.708333,10.125,length=22/24,grade=bedroom+push(22,.092,.49,.68),zoom=1.135,pan=.39,tilt=.7,comment='把床脚和木楔放进一句抱怨，收尾再回到同一位置。')
mark(2,wake,""").replace("stand=C.put('g5'", """mark(36,wake+19.08333,'松开的木楔','视线落在床脚边滑出的木楔上。')
stand=C.put('g5'""")
f.write_text(t,encoding='utf8')
p=work/'publish.py';p.write_text(p.read_text('utf8').replace('len(items)==35','len(items)==36').replace('35 个','36 个'),encoding='utf8')
for x in ['speechcheck.json','s1_x48_cut.mp4','edl.json','qc.json','zh.srt']:
 (stage/'v2').mkdir(exist_ok=True);shutil.copy2(stage/x,stage/'v2'/x)

