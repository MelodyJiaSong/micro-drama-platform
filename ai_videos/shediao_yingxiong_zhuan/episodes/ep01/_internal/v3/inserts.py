def detailed(r,k,fig,fr,to):
 root,body,head,limbs=fig;sid=r['sid'];mv=r['moves'].get(str(k),'idle')
 if k==2 and sid=='a05':
  wrist=limbs[0][2]
  bag=reveal(bone('钱袋',wrist,(0,-.019,-.107)),fr,to)
  loft('钱袋布',bag,(0,0,0),[(-.079,.031,.037),(-.053,.072,.049),(.001,.071,.047),(.053,.031,.031),(.071,.052,.031)],'665439',24)
  for i in [-1,1]:
   cable('袋绳',bag,[(0,-.043,.041),(.042*i,-.034,.019),(.045*i,-.033,-.048)],.005,'B69B72')
  c=rod('铜钱',bag,(0,0,.067),(0,-.005,.073),.023,'BA8B4E',N=22)
  block('方孔',c,(0,0,.005),(.008,.008,.008),'624733')
 if k==6 and sid in ('c27','c28','c29','c30','c31','c32'):
  # The same square bamboo lantern goes from hand to snow.
  p=limbs[0][2] if sid<'c29' else None
  z=(0,0,-.477)if p else (.492,.294,.031)
  q=reveal(bone('手提灯',p,z),fr,to)
  m=mat('FFD991');bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Emission Color'].default_value=(1,.562,.145,1);bs.inputs['Emission Strength'].default_value=2.1
  block('灯笼纸',q,(0,0,.133),(.165,.165,.234),'FFD991')
  for j in (-1,1):
   block('灯笼座',q,(0,0,.136+j*.126),(.201,.201,.023),'87542F')
   for n in (-1,1):block('灯笼篾',q,(j*.084,n*.084,.136),(.014,.014,.248),'694528')
  cable('提梁',q,[(-.084,0,.264),(-.075,0,.381),(0,0,.408),(.081,0,.385),(.084,0,.268)],.008,'724223')
  b=lamp('灯芯反光',(0,-.127,.14),11,(1,.41,.122),.142,None,'POINT');b.parent=q
  for f,e in [(fr-1,0),(fr,12),(to,12),(to+1,0)]:b.data.energy=e;b.data.keyframe_insert('energy',frame=f)
 if k==8 and sid in ('c29','c30','c31','c32','c33'):
  # Distinct, non-graphic details of the right shoulder dressing and loose, folded bandage.
  if sid in ('c29','c30','c31'):
   reveal(oval('衣痕',body,(-.157,-.136,.417),(.064,.011,.072),'451D1A'),fr,to)
  else:
   t=reveal(bone('白布结',body,(-.159,-.128,.425)),fr,to)
   for n in (-1,1):
    cable('裹布',t,[(.038,.117,.071),(.016,-.016,.033),(.008,-.034,-.009),(.036*n,-.077,-.042),(.052*n,-.082,-.129)],.024,'E6DCC7',[1,1,1,.92,.43])
   oval('结扣',t,(.012,-.049,-.011),(.031,.041,.037),'D8D0C0')
 if k==8 and sid=='e21':
  # The trailing and leading loop are rigged to the hand and bridle in the moving coordinate system.
  a=reveal(bone('索圈轨迹',None,(0,0,0)),fr,to)
  cable('套环',a,[(.166*cos(i*pi/9),.226*sin(i*pi/9),.028*cos(i*pi/4.5))for i in range(19)],.0105,'BD9A73')
  for i in range(28):
   d=i/27;t=ease((d-.104)/.58)
   x=-.181+1.552*t;y=.516-1.696*t;z=2.054-.298*t+.731*sin(pi*t)
   dx=2.16*(d-.5)*.914;dy=-2.16*(d-.5)*.407
   key(a,fr+round((to-fr)*d),(x+dx,y+dy,z),(87-13*t,19+126*t,55*t))
  # A segment with animated endpoints tracks each end. The bottom lags the high point.
  for segment in (0,1):
   q=rod('套绳',None,(0,0,0),(0,0,1),.009,'BC966A')
   for f0 in (fr-1,to+1):q.scale=(.00001,)*3;q.keyframe_insert('scale',frame=f0)
   for i in range(28):
    d=i/27;t=ease((d-.104)/.58)
    delta=Vector((2.16*(d-.5)*.914,-2.16*(d-.5)*.407,0))
    w=Vector((-.181,.516,2.054))+delta
    v=Vector((-.181+1.552*t,.516-1.696*t,2.054-.298*t+.731*sin(pi*t)))+delta
    mid=(w+v)*.5-Vector((.012,.021,.218*(1-t*.71)))
    left,right=(w,mid) if segment==0 else (mid,v)
    f=fr+round((to-fr)*d);q.location=left;q.rotation_euler=(right-left).to_track_quat('Z','Y').to_euler('XYZ',q.rotation_euler);q.scale=(1,1,(right-left).length)
    for field in ('scale','location','rotation_euler'):q.keyframe_insert(field,frame=f)
 if k==14 and sid=='f07':
  b=reveal(bone('素服包',body,(.03,-.438,.265)),fr,to)
  oval('包裹',b,(0,0,0),(.228,.126,.093),'CFC2AE')
  for n in (-1,1):
   cable('素结',b,[(.193*n,.05,-.013),(.146*n,0,.068),(.043*n,0,.092),(0,-.024,.116),(.058*n,-.067,.091)],.027,'CBC2A9',[1,1,.8,.86,.47])
 if k==6 and sid=='f01':
  q=reveal(bone('素花初戴',limbs[0][2],(.008,-.024,-.121)),fr,to)
  for n in range(7):
   a=n*2*pi/7
   oval('白绢',q,(.004,.028*cos(a),.028*sin(a)),(.018,.022,.022),'FBF4DD')
 if k==6 and sid in ('e30','e33'):
  q=reveal(bone('夹被',body,(0,-.212,.199)),fr,to)
  oval('被罩',q,(0,0,0),(.221,.123,.192),'D9CCB8')
  for i in [-2,-1,0,1,2]:
   cable('绗线',q,[(-.168,-.055,i*.059),(-.049,-.128,i*.056+.033),(.097,-.099,i*.069),(.154,-.03,i*.037)],.006,'AA9B81')
 if k==6 and sid=='d02':
  o=reveal(bone('量袖',body,(.03,-.373,.373)),fr,to)
  cable('软尺',o,[(-.226,0,-.22),(-.093,-.046,.049),(.074,-.047,.061),(.186,-.046,.072),(.288,.019,-.029)],.0107,'D5B180')
  for i in range(12):rod('刻度',o,(-.081+.02*i,-.059,.047+i*.0019),(-.081+.02*i,-.059,.064+i*.0019),.002,'51301D')
 if k==3 and sid in ('d35','d36','d37'):
  q=reveal(bone('断绳',limbs[0][2],(0,.025,-.057)),fr,to)
  for i in [-1,1]:
   cable('残麻绳',q,[(i*.035,-.026,.03),(i*.047,-.024,.003),(i*.031,-.021,-.056),(i*.045,-.019,-.124)],.0067,'C1A475')
 if k==5 and sid in ('e12','e13'):
  for n in range(7):
   r0=reveal(bone('蹄印',None,(.71+.258*n,-.874+.201*sin(n*3.48),.019)),fr,to)
   cable('蹄印阴影',r0,[(.069*cos(q*.636-1.92),.074*sin(q*.636-1.92),0)for q in range(8)],.012,'2B1E14')
 if k==10 and sid=='e14a':
  q=reveal(weapon(None,'狼牙棒'),fr,to)
  key(q,fr,(1.19,-1.163,1.079),(18,-66,0));key(q,fr+7,(1.144,-1.196,.49),(68,-43,82));key(q,fr+13,(1.38,-1.182,.159),(82,-40,173));key(q,fr+17,(1.402,-1.177,.217),(81,-33,179));key(q,fr+24,(1.422,-1.113,.092),(86,-51,194));key(q,to,(1.427,-1.112,.093),(86,-52,195))

 if sid=='a05'and k==2:
  c=reveal(bone('赏钱',limbs[0][2],(0,-.034,-.069)),fr,to)
  rod('铜钱',c,(0,0,-.003),(0,0,.003),.025,'BE915A',N=28)
  block('方孔',c,(0,0,.006),(.007,.007,.005),'443110')
 if k==7 and sid in ('b09','b10','b11','b12'):
  h=reveal(bone('竹笠',head,(0,.014,.207)),fr,to)
  loft('斗笠',h,(0,0,0),[(-.032,.285,.264),(-.022,.291,.266),(.002,.253,.235),(.064,.138,.133),(.099,.057,.058),(.124,.031,.031)],'967347',64)
  for i in range(32):
   a=i*pi/16
   rod('笠棱',h,(.056*cos(a),.058*sin(a),.102),(.288*cos(a),.268*sin(a),-.021),.0034,'5F462E',.0039)
  for i in (-1,1):
   cable('笠绳',h,[(i*.162,.021,.006),(i*.098,-.019,-.144),(i*.018,-.139,-.259)],.0035,'795631')
  for n in range(8):
   rj=.283-.011*n
   cable('积雪',h,[(rj*cos(.25*i-n*.027),.934*rj*sin(.25*i-n*.027),-.011+n*.0059+.0024*cos(i))for i in range(23)],.0049,'C1CCD3')
 if sid=='c03'and k==7:
  # Frame of capture. Travel on the incoming diagonal before the wrist closes.
  c=fr+int(.29*(to-fr));end=Vector((-1.215,-2.155,2.072))
  begin=Vector((1.289,-2.388,2.09));d=(end-begin).normalized()
  flying=reveal(arrow(None,begin-d*.523,begin+d*.281,.0068),fr+1,c-1)
  key(flying,fr+1,begin-d*.523);key(flying,c-1,end-d*.39)
 if sid=='a41'and k==2:
  rng=random.Random(244)
  for j in range(19):
   a=j*pi*2/19
   o=reveal(oval('浮土',None,(-.034+.302*cos(a),-2.324+.22*sin(a),.02),(.067,.053,.034+.032*rng.random()),rng.choice(['4F3929','553728','3E2D1D'])),fr,to)
 if sid=='e18'and k==6:
  a=reveal(bone('绳带',body,(0,-.251,.263)),fr,to)
  cable('缚带',a,[(-.372,-.134,-.004),(-.089,0,-.025),(.111,.023,-.02),(.334,-.145,.009)],.011,'AD936A')
