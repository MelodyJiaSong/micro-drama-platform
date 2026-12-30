# Blender 5.2 · 手部复排。另存后由验收脚本检查，原版不受影响。
from pathlib import Path
import sys,json
base=Path(__file__).resolve().parent
src=(base.parent/'motions.py').read_text('utf8')
src=src.replace("root=Path(__file__).resolve().parents[2]","root=base.parents[2]").replace("Path(__file__).with_name('skills.json')","(base.parent/'skills.json')").replace("path=root/item['model']","path=base/(item['id']+'.blend')")
src=src[:src.rindex('for item in skills:')]
src=src.replace("for n,l in lens.items():\n b=arm.edit",'''names=['thumb','index','middle','ring','little']
for suf in ['.L','.R']:
 for digit in names:
  for j in range(3):lens[digit+str(j)+suf]=.03
 lens['metacarpal'+suf]=.08
for nm in ['缨','避让','受术','飞剑','弧杖']:lens[nm]=1
for j in range(9):lens['rod'+str(j)]=.12
for n,l in lens.items():
 b=arm.edit''')
src=src.replace("if t=='grip' or", "if n not in ['pelvis','head','chest'] and t not in ['thigh','shin','foot','arm','fore']:continue\n if t=='grip' or")
src=src.replace("l-.21,.062","l-.21,.042")
src=src.replace("def bake(item):",Path(base/'手型.py').read_text('utf8')+'\ndef bake(item):')
src=src.replace("global last","global last\n reset(item)")
src=src.replace("last={};s.timeline_markers.clear()","last={};s.timeline_markers.clear();k=int(item['id'][1:]); tipposes=[]")
src=src.replace("  up=R@Z;right=R@X;front=R@(-Y)", "  "+"""if k in (1,2,3,4,27,28,29,76,77,57,81):center,R,goals=stance(k,f)
  up=R@Z;right=R@X;front=R@(-Y)""")
a=src.index("   if item['id']=='k001':")
b=src.index("   spacing=.182",a)
src=src[:a]+"""   if k in (1,2,3,4):
    gripmid,pole=staff(k,f,center,up,front,right)
   elif k==8:
    gripmid=center+up*(.24+.26*ease(f,11,25)-.09*ease(f,35,52))+front*(.25+.19*ease(f,16,33))
    pole=(right+up*(.15-.35*ease(f,14,27))).normalized()
"""+src[b:]
src=src.replace("   elbow,hand=joint", """   if k in (57,81):
    contact,axis=rod(k,f,a);palm=-Y;v=contact-sh-.084*palm
   if k==76:
    palm,pt=fingerpose(f,a);v=pt-sh
   if k==77:
    palm,pt=flick(f,a);v=pt-sh
   elbow,hand=joint""")
src=src.replace("palm if two or tool=='弓' else","palm if two or tool=='弓' or k in (57,76,77,81) else")
src=src.replace("   place('grip'+suf,hand+.084*direct,wd,f)", """   if k in (57,81):wd=axis
   place('grip'+suf,hand+.084*direct,wd,f)
   digits(k,tool,a,suf,f,hand,direct,wd,right,front,up,place,tipposes)
   if a==-1:special(k,f,hand+.084*direct,wd,place)
""")
src=src.replace(" f=1\n for j,b in enumerate", """ if k in sequence:
  count,marks=sequence[k]
  for at,label in marks:s.timeline_markers.new(label,frame=at)
  for i in range(1,count+1):solve(i,*stance(k,i))
  f=count+9
 else:
  f=1
  for j,b in enumerate""")
i=src.index("  for j,b in enumerate")
j=src.index(" s.frame_start",i)
src=src[:i]+src[i:j].split('\n')[0]+'\n'+'\n'.join(' '+a for a in src[i:j].split('\n')[1:])+'\n'+src[j:]
src=src.replace(' s.frame_start=1;', ' s.frame_start=1;').replace(' path=base/', ' finish(item,act,tipposes)\n path=base/')
src=src.replace('    v=contact-sh-.084*palm',"""    if k in (1,2,3,4):palm=unit(.52*front+.19*up-a*.78*right,front)
    v=contact-sh-.084*palm""")
src=src.replace('a*right*.58-up*.98-front*.13','((-X*.88+Z*(.85-1.4*ease(f,41,73))) if k==76 and a<0 else a*right*.58-up*.98-front*.13)')
src=src.replace("for test in range(16):","for test in range(0 if k==1 else 16):")
src=src.replace("wd*.217","wd*(.2574 if tool=='鞭'else .2992)").replace('knot+.044*wd+aim','knot+aim')
src=src.replace('  f+=10 if j==0','  f+=10 if j==0')
src=src.replace(" else 9)"," else (13 if k in slow else 9))").replace("i*pi/8 if b[2]=='O'else 0);f+=3","i*pi/8 if b[2]=='O'else 0);f+=(5 if k in slow else 3)")

slow={9,11,13,14,15,18,20,25,26,32,33,35,37,44,45,46,54,56,60,61,64,65,66,68,69,71,72,73,82,88,89,95,96,99,100,102,111,113,115,116,117,119,122,124,125,126,135,137,147,151}
src=src.replace("   place('thigh'+suf", """   if k==149 and a==1:
    # 左足压杆后以左手接管。分开烘焙接触点与交接。
    pickup=ease(f,29,38)
    take=rig.pose.bones['grip.L'].location.copy()
    hold=foot+.099*(front if foot.z>.32 else -Y)-.078*Z
    if f<23:hold=V((.142,-.67,1.33)).lerp(hold,ease(f,15,23))
    place('弧杖',hold.lerp(take,pickup),X.lerp(Z,pickup),f)
   place('thigh'+suf""")
src=src.replace("   wd=v.normalized()", """   wd=v.normalized()
   if k==112:wd=unit(front+.45*sin(f*.17)*X+.093*(cos(f*.43)*X+sin(f*.43)*Z),front)
   if k==113:wd=unit(front+.14*sin(f*.38)*X+(.28-.005*f+.093*cos(f*.73))*Z,front)
   if k==115:wd=unit(front-.82*Z+.33*cos(f*.48)*X,front)
   if k==116:wd=unit(right*(1 if f<2 else 1)+.19*sin(f*.44)*up,front)
   if k==117:wd=unit(front+.24*cos(f*.24)*right-.18*up,front)""")
src=src.replace(" for i in range(1,count+1):solve(i,*stance(k,i))"," for i in range(1,count+1):solve(i,*stance(k,i))")
src=src.replace("knee,foot=joint(hip,foot,front+a*.38*right,.46,.43)", """hint=front+a*.38*right
   if k in (15,69,151)and a>0:hint=.9*right+.65*front+.18*up
   if k in (35,99)and a<0:hint=-.85*right+.56*front+.26*up
   knee,foot=joint(hip,foot,hint,.46,.43)""")
src=src.replace("f+=10 if j==0 or j==len(beats)else", "f+=(17 if k in (26,60) and j==0 else 10) if j==0 or j==len(beats)else (17 if k in (72,111,128,137,138,141,143) and j<len(beats) else 0) if k in (72,111,128,137,138,141,143) and j<len(beats) else")
src=src.replace("   spacing=.182",'''   if k==26:
    draw=ease(f,4,23);hit=ease(f,26,46);ret=ease(f,49,67)
    sweep=1.22*(1-hit)+.23*ret
    pole=unit(-right*sin(sweep)+front*cos(sweep)+up*(.95-.55*hit-.03*ret),front)
    gripmid=center+up*(.54+.21*draw-.28*hit)+front*(.07+.31*hit-.22*ret)-right*(.265-.28*hit)
   if k==60:
    pull=ease(f,12,30);press=ease(f,32,54);ret=ease(f,55,67)
    arc=2.24-.73*pull-1.78*press+.72*ret
    pole=unit(front*cos(arc)+up*sin(arc)+right*.14,front)
    gripmid=center+up*(.53-.24*press+.14*ret)+front*(.15+.18*press-.1*ret)-right*.142
   spacing=.182''')
src=src.replace("  up=R@Z;right=",'''  if k==60:
   pressure=ease(f,32,54)-ease(f,55,67)
   center=V((.02,-.11*pressure,.768-.133*pressure));R=Quaternion(Z,.21)@Quaternion(X,.06+.4*pressure)
  up=R@Z;right=''')
src=src.replace("   spacing=.182",'''   if k in (94,111):
    z=max(pole.z,-(gripmid.z-.116)/1.068)
    hor=V((pole.x,pole.y,0))+.41*max(0,-pole.z-.45)*front
    pole=unit(hor,front)*(max(0,1-z*z)**.5)+Z*z
   spacing=.182''')
src=src.replace("   elbow,hand=joint",'''   lowhand=k in (12,18,19,53,54,55,58,59,65,66,114,115,124,126) and a==(1 if k==55 else -1)
   if lowhand:
    v.z=max(v.z,.264-sh.z)
   elbow,hand=joint''')
src=src.replace("   if two:wd=pole",'''   if lowhand:
    length={'左绳':.2992,'鞭':.2574,'刀':.82,'剑':.95,'棒':1.12}[tool]
    level=(hand+.084*direct).z
    z=min(wd.z,(level-.082)/.29)
    z=max(z,-(level-.081)/length)
    hor=V((wd.x,wd.y,0))
    steer=max(0,min(1,(-wd.z-.35)*1.7))
    hor=hor*(1-steer)+unit(V((front.x,front.y,0))+.21*a*right,-Y)*steer
    wd=unit(hor,front)*(max(0,1-z*z)**.5)+Z*z
   if k==54 and a==-1:
    angle=.27-1.45*ease(f,4,23)+2.04*ease(f,24,54)-.9*ease(f,56,75)
    wd=unit(X*sin(angle)-Y*cos(angle)-Z*(.21+.12*ease(f,23,63)),front)
   if two:wd=pole''')
src=src.replace("   if lowhand:\n    v.z", "   if lowhand or k in (75,107):\n    v.z")
src=src.replace("   if k in (15,69,151)and a>0:",'''   if k in (15,69,151) and a<0:hint={15:V((-.696,-.719,.8)),69:V((.031,-1,.4)),151:V((-.696,-.719,0))}[k]
   if k==121:hint=a*X+.24*Z
   if k in (15,69,151)and a>0:''')
src=src.replace("center=V((0,0,.504))","center=V((0,0,.524))")
src=src.replace("  place('pelvis',center", """  if k==121:
   center.z=max(center.z,.5-.45*min(0,up.z))
  place('pelvis',center""")
src=src.replace("  for (a,suf),(v,foot) in zip", """  if k==94:
   z=max(pole.z,-(gripmid.z-.118)/1.068)
   pole=unit(V((pole.x,pole.y,0)),front)*(max(0,1-z*z)**.5)+Z*z
  for (a,suf),(v,foot) in zip""")
src=src.replace("   f+=(17 if", "   f+={(54,2):16,(66,1):9,(94,5):12,(126,3):12}.get((k,j),0)\n   f+=(17 if")
exec(compile(src,'动作_手型组合','exec'))
keys=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
for item in skills:
 if not keys or item['id'] in keys:
  for bone in rig.pose.bones:bone.matrix_basis=__import__('mathutils').Matrix.Identity(4)
  bake(item)
  print('已保存',item['id'],flush=True)
