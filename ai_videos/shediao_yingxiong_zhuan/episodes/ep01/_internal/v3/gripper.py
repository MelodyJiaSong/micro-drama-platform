def fist(k,P,side,h):
 # Local +Z runs along a vertical shaft. The folded finger pads meet the 18 mm shaft, thumb opposes forefinger.
 anchor=bone('握持位',P,(0,0,-.065))
 oval('手掌',anchor,(side*.028,.023,.001),(.034,.041,.053),h)
 oval('手腕',anchor,(side*.013,.028,.035),(.038,.041,.042),h)
 for j in range(4):
  z=(1.5-j)*.0202;y=.016+.006*abs(1-j)
  base=(side*.042,y,z);mid=(side*.037,-.022,z-.003);tip=(side*.016,-.032,z-.005)
  end=(-side*.009,-.023,z-.004)
  cable('屈指',anchor,[base,mid,tip,end],.0121,h,[1.12,1.04,.95,.84])
  oval('指节',anchor,mid,(.0126,.013,.0115),h)
  oval('甲片指',anchor,(side*.021,-.042,z-.005),(.007,.0027,.0063),'CE9E83')
 cable('拇指',anchor,[(side*.026,.044,.031),(-side*.013,.027,.043),(-side*.029,-.011,.027),(-side*.021,-.027,.016)],.0156,h,[1.29,1.14,1,.9])
 return anchor
def grip_for(k,r,j):
 mv=r['moves'].get(str(k));sid=r['sid']
 if k==1:return True
 if k==3 and sid=='b01'and j:return True
 if k==6 and sid in ('c27','c28') and not j:return True
 if sid=='a05'and k==2 and not j:return True
 if k==5 and 'pillion'in r['actors'].get(str(k),[]):return False
 if sid in ('c19','c20')and k==7:return True
 if sid in ('c13','c30','c32','d35','d36','d37','e22','e33','f20'):return False
 if k==4 and pl=='grove':return True
 if sid=='b24':return False
 if sid=='c03' and k==7 and j==1:return True
 if sid in ('c10','c11') and j==1:return True
 if mv in ('halberd','pair','pull','carve','bow','clap'):return True
 if mv=='shoot':return True
 if mv=='drink' or mv=='bowl':return j==1
 if sid in ('c24','c26')and j==0:return True
 if sid=='c11a'and j==1:return True
 if mv in ('drop','guard','return','thrust','feint','swing','slash','order'):
  return k==2 or j==1 or k==3
 if 'ride'in r['actors'].get(str(k),[])and mv not in ('point','open','invite'):return True
 return False
def hold_hands(k,r,fr,to):
 if k not in gloved:return
 for j,(hand,fist)in enumerate(gloved[k]):
  grip=grip_for(k,r,j)
  for f in (fr,to):
   q=1 if grip else .00001
   hand.scale=(.83,.84,.81)if not grip else (.00001,)*3
   hand.keyframe_insert('scale',frame=f);key(fist,f,sc=q)
