from pathlib import Path
import shutil
z=Path(__file__).resolve().parent
last=z.parents[1]/'ep04_s44_stage13/_internal'
shutil.copytree(last/'art',z/'art',dirs_exist_ok=True)
for pat in ['stage*.png','camera*.png','audit*.png','cast/linger_views.png']:
 for p in last.glob(pat):shutil.copyfile(p,z/p.relative_to(last))
for f in ['pack.py','publish.py','register.py','preflight.py','verify.py']:
 s=(last/f).read_text('utf-8-sig').replace('stage13','faces14').replace('带景走位与表情 13','通用表情 14').replace("assert 'color12' in link","assert 'stage13' in link")
 if f=='pack.py':
  s=s.replace('表情板只参考指定神态','三联表情板从左到右为开心、悲伤、愤怒，仅校准同一人在不同情绪下的面部特征。本镜只演下述剧情反应')
  s=s[:s.index(' faces={')]+""" faces={
  '李逍遥':('xiaoyao',{1:'闻声一惊',3:'想解释又忍住',7:'诚恳请求',8:'紧张戒备'}),
  '赵灵儿':('linger',{1:'惊讶回头',3:'急切维护',5:'柔声求情',8:'担心逍遥'}),
  '姥姥':('laolao',{1:'警惕拦路',2:'愤怒喝止',4:'严肃追问',6:'由怒转为担忧',8:'警惕审视'})}
"""+s[s.index(" for r in g['inputs'][1:]:"):]
  s=s.replace("stem,emotions,choices=faces[who];pick=choices[n]","stem,acting=faces[who]")
  s=s[:s.index("  em=add")]+"""  em=add(z/'cast'/(stem+'_faces.png'),who+' · 开心 / 悲伤 / 愤怒','identity')
  prefix+=tag+' 锁定'+who+'的面容、发型、服色和真人头身比例，'+em+' 为其通用表情参考，本镜演出'+acting[n]+'。'
"""+s[s.index(" assert len([r for r in refs"):]
 (z/f).write_text(s,'utf8')
