from pathlib import Path
for f in ['speak','audio_stage','finish','build','screen']:
 p=Path(f+'.py')
 s=p.read_text('utf8').replace("('l22b' if lid=='l22' else lid)","lid").replace("({'l22':'l22b','l59':'l59b'}.get(lid,lid))","lid").replace("({3:'3b',8:'8b'}.get(i,str(i)))","str(i)").replace("({3:'3b',8:'8b'}.get(s['i'],str(s['i'])))","str(s['i'])").replace("range(1,10)","range(1,6)").replace("len(data)!=72","len(data)!=40").replace("len(data)==72","len(data)==40").replace("8847","8848").replace("'/Atlas.zip'","'/Judge.zip','/map.html'").replace("Atlas","订单超时")
 p.write_text(s,'utf8')
