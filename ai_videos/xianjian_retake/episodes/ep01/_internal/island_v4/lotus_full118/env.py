# Additional dressings for the full rehearsal. All transforms shared.
G=V(cal['anchors']['观音']);K=V(cal['anchors']['符叶']);P=V(cal['anchors']['桃林']);B=V(cal['anchors']['林口']);T=V(cal['anchors']['双青叶']);J=V(cal['anchors']['东岔'])
guardp=[o.location.copy() for o,_ in guards]
faces=[-R,-D,-D,R,D,R]
for j,(base,parts)in enumerate(guards):
 base.rotation_euler.z=yaw(faces[j])
marble=M('白玉','C9DFDA','FFFDE6',4,.35,.16,.013,glow=.16)
jade=M('玉雕','559080','90BDB3',3,.5,.19)
pollen=M('金箔','CE8943','FFE4A0',5,.38,.37,glow=.17)
russet=M('朱砂','741C16','AA3A27',5,.64)
dress=M('被衾','732828','C06447',9,.77)
fig=empty('白玉像主控',G)
block(fig,'白玉八角地台',(0,0,-.31),(7.85,7.85,.62),stone,grey,8,pi/8)
# Lotus seat, hanging sleeves, hair, facial features and engraved pedestal.
pair(fig,loft(fig,'净瓶衣褶',[(1.31,.63,.54),(1.48,.669,.47),(1.79,.48,.39,0,-.104),(2.49,.34,.31,.059,-.03),(2.68,.342,.325),(3.09,.405,.347),(3.31,.44,.305),(3.59,.224,.214),(3.794,.185,.161)],marble,52,.08),add(fig,'B.白衣',2.58*Z,(1.34,1.21,2.43),'F3EFE3',16))
pair(fig,ball(fig,'白玉容颜',(0,-.07,4.006),(.56,.523,.687),marble),ball(fig,'B.白玉',Z*4.076,(.588,.59,.888),'E8EADF'))
for j in range(19):
 a=2*pi*j/19
 add(fig,'莲座花瓣',V((cos(a),sin(a),0))*.84+Z*1.465,(.29,.232,.45),marble,'sphere',(.93,0,a+pi/2))
for sign in (-1,1):
 rod(fig,'垂袖',(sign*.334,0,3.32),(sign*.609,-.155,2.626),.354,marble,16)
 rod(fig,'垂袖',(sign*.61,-.155,2.626),(sign*.169,-.424,2.954+.147*sign),.328,marble,18)
 ball(fig,'合掌',(sign*.069,-.44,3.179),(.126,.119,.372),marble)
 rod(fig,'眉',(sign*.03,-.339,4.059),(sign*.18,-.285,4.088),.018,jade)
 rod(fig,'闭目',(sign*.039,-.33,4.007),(sign*.141,-.305,4.021),.012,jade)
 rod(fig,'衣带',(sign*.31,-.206,3.42),(-.18*sign,-.345,2.91),.038,pollen)
 for j in range(7):
  a=.15+j*.106;rod(fig,'垂衣',(sign*a*.45,-.292,2.52),(sign*a*.59,-.473+.227*a*a,1.495),.046,marble)
ball(fig,'法髻',(0,.068,4.304),(.472,.409,.482),marble)
ball(fig,'冠',(0,.064,4.578),(.28,.266,.235),pollen)
rod(fig,'鼻梁',(0,-.31,4.068),(0,-.363,3.949),.05,marble)
rod(fig,'唇',(-.06,-.32,3.883),(.06,-.32,3.883),.016,jade)
for rr in (.85,.925):
 a=ring(fig,'光轮',(0,.428,3.972),rr,.0185,pollen,64);a.rotation_euler.x=pi/2
add(fig,'B.背光',V((0,.427,3.97)),(1.843,.078,1.843),'C4DCDA','sphere')
def writing(par,text,p,size,mat,angle=0):
 curve=bpy.data.curves.new('石刻','FONT')
 curve.body=text;curve.size=size;curve.extrude=.0035;curve.resolution_u=4;curve.align_x='CENTER';curve.align_y='CENTER'
 curve.font=font
 ob=bpy.data.objects.new('题字·'+text,curve);cine.objects.link(ob);ob.parent=par;ob.location=p;ob.rotation_euler=(pi/2,0,angle)
 curve.materials.append(mat);ob.color=mat.diffuse_color
 bpy.context.view_layer.update()
 m=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get()));t=add(par,'石刻字',p,(1,1,1),mat,m,(pi/2,0,angle));bpy.data.objects.remove(ob,do_unlink=True)
 return t
font=bpy.data.fonts.load('C:/Windows/Fonts/simkai.ttf')
block(fig,'玉座铭板',(0,-.938,.689),(1.55,.054,.762),jade,'83968B')
for v in (-1,1):rod(fig,'铭板框',(-.784,-.984,.688+v*.38),(.784,-.984,.688+v*.38),.027,pollen)
writing(fig,'苦海无涯',(0,-.974,.855),.302,marble)
writing(fig,'回头是岸',(0,-.974,.53),.302,marble)
signpost=empty('林中苔石',P+R*1.44);signpost.rotation_euler.z=-pi/4
block(signpost,'石匾基',(0,0,.975),(1.22,.944,2.01),rock,dark,8,pi/8)
block(signpost,'洞天匾',(0,-.477,1.10),(.63,.097,1.56),stone,grey)
for j,ch in enumerate('仙灵洞天'):writing(signpost,ch,(0,-.549,1.62-j*.357),.335,ink)
# Forest floor & blossom grove
for j in range(160):
 q=random.choice([B,P]);v=q+D*rng(-9,16)+R*random.choice([-1,1])*rng(1.85,7.35)
 if q==P and (v-P).dot(D)<-.85:continue
 if q==B and (v-B).dot(D)>1:continue
 ball(None,'灌木',v+Z*rng(.12,.52),(rng(.65,1.89),rng(.65,1.28),rng(.6,1.47)),moss if j%2 or q==B else blossom)
for j in range(3):
 v=B-D*(5.9+j*.751)+R*(.55-j*.59)
 block(empty('落叶痕',v),'枯叶',(.11,0,.046),(.589,.332,.092),leather,'796244','sphere',j*.82)
for j in range(83):
 leaf0=ball(None,'落桃花',O,(.07,.106,.018),pale if j%3 else blossom)
 pos=P+D*rng(-4.2,4.83)+R*rng(-2.36,2.36)
 f0=at(92)+random.randrange(-45,174)
 record(leaf0,f0-1,scale=.00001)
 for u0 in range(16):
  tt=u0/15;record(leaf0,f0+u0*5,pos+R*(.68*sin(tt*4+j))+D*.43*tt+Z*(3.79-3.76*tt),(tt*6,j*.114,tt*5),(.067,.082,.01))
# Inn memory
bed=V((175,20,0));room=empty('旧日客栈',bed)
for z,dim,mat0 in [(-.17,(9,9,.33),wood),(.287,(2.73,1.64,.582),wood),(.64,(2.53,1.58,.174),iv)]:
 block(room,'床榻',Z*z,dim,mat0,'9B7963')
block(room,'床靠',(-1.345,0,.924),(.111,1.712,1.181),wood,'684632')
block(room,'客房木窗',(0,1.628,1.426),(7,.12,3.28),leather,'996854')
for j in range(19):add(room,'木棂',(-2.65+j*.291,1.49,1.41),(.047,.083,3.13),wood)
block(room,'枕',(-.877,.03,.838),(.65,1.174,.23),iv,'F1DBC6','sphere')
aunt=empty('李大娘呼吸',(.182,0,.841),room)
pair(aunt,ball(aunt,'被褥',O,(1.964,1.268,.433),dress),add(aunt,'B.病中',(0,0,.037),(1.84,.928,.434),'D5A344','sphere'))
ball(aunt,'肩',(-.65,.028,.098),(.467,.694,.278),linen)
for i in range(0):
 rod(aunt,'被边',(-.66,-.523+i*.143,.113),(-.43,-.52+i*.143,.13),.051,dress)
q=empty('病榻枕面',(-.869,.036,1.036),room);q.rotation_euler=(1.28,-.08,-pi/2)
pair(q,ball(q,'病容',O,(.239,.198,.32),skin),ball(q,'B.病容',O,(.27,.235,.33),'DEB454'))
ball(q,'盘发',(0,-.055,.072),(.274,.192,.298),hair)
ball(q,'发髻',(0,-.084,.195),(.184,.155,.164),hair)
for k in [-1,1]:
 rod(q,'闭眼',(.018*k,.094,.02),(.084*k,.07,.023),.01,ink)
 rod(q,'眉',(.014*k,.091,.062),(.085*k,.069,.069),.011,hair)
rod(q,'面',(.0,.083,.065),(0,.125,-.027),.028,skin);rod(q,'唇',(-.039,.092,-.072),(.039,.092,-.072),.012,lip)
for f in range(0,67,3):record(aunt,at(50)+f,(.188,0,.84+.014*sin(f*.109)),scale=(1,1,1+.042*sin(f*.109)))
talis=empty('五符主控')
for ix in range(5):
 ang=(ix-2)*.185
 add(talis,'灵符',rz(ang,.07*Y)+ix*.004*Z,(.106,.222,.004),pollen,'cube',(0,0,ang))
 for k in range(6):
  add(talis,'朱砂',rz(ang,V((0,k*.022,.0037+ix*.004))),(.057,.005,.002),russet,'cube',(0,0,ang+sin(k*2)))
add(talis,'B.五符',(0,.067,.008),(.168,.244,.035),'FCC22D')
second=empty('换叶站·对岸褐叶');pad(second,1.31,True,True)
deco=empty('换叶站·来路褐叶');pad(deco,1.31,True,True)
# Sheathing sword
blade=empty('还刀');pair(blade,rod(blade,'刃',O,Z*.762,.037,steel,7),rod(blade,'B.刃',O,Z*.762,.042,'40505A'))
rod(blade,'柄',-Z*.185,O,.038,ink);rod(blade,'格',-.081*X,.081*X,.027,metal)
for n in (16,17,18,19,36,57,58,59,65,66,77,78):
 v=V(cal['shots'][n-1]['view']['p']);v.z=-.209
 for ii in range(2):fxring(v,at(n,.16)+ii*4,.96,1.7)
hits=[at(26,.47),at(38,.83),at(40,.88),at(53,.102),at(61,.648),at(71,.52)]
for ij,(base,parts) in enumerate(guards[:5]):
 f=hits[ij]
 for idx,o in enumerate(parts):
  if idx==0:continue
  for df,v,ang in [(0,O,0),(4,-.056*Y,.04),(14,-.488*Y-.10*idx*Z,.32),(24,-1.18*Y-.38*idx*Z,.819),(32,-1.44*Y-.55*idx*Z,1.37)]:
   record(o,f+df,o.location+idx*v*.74,(ang,.069*idx*ang,.085*ang))
  record(o,f+23,scale=1);record(o,f+32,scale=.00001)
 for j in range(33):
  b=empty('石屑%d'%ij,O,base);r=rng(.094,.371)
  pair(b,add(b,'崩石',O,(1.36*r,1.18*r,1.23*r),rock if j%4 else basalt,'drop'),add(b,'B.崩石',O,(1.27*r,1.32*r,1.1*r),dark,'drop'))
  start=f+int(j*.39);v0=V((rng(-.32,.32),.09,rng(.71,2.62)))
  out=V((rng(-.92,1.21),rng(-1.92,.02),.08+r*.42))
  if ij in (0,1,2) and j%7==0:
   out.y=-3.02;out.z=-.5
   splash(base.location+rz(yaw(faces[ij]),out)+Z*.32,start+19,1.16,10)
  record(b,start-1,scale=.00001)
  for k in range(11):
   phase=k/10;record(b,start+2*k,blend(v0,out,phase**1.47)+Z*(.42*sin(pi*phase)),(j+phase*3,phase*5,j*.75),1)
