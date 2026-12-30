"""一体长枕，两端本色包布，中段枕巾。对照 EP02 236.71 秒和 287.96 秒。"""
from math import pi, sin, cos, exp, sqrt
def bolster(R,x,y,z):
 from roomlib import mat, V
 core=mat('枕芯本色麻','8E6044',.83,style='linen')
 wrap=mat('枕巾驼色亚麻','BE9F7B',.852,style='linen')
 hem=mat('枕套缝口','997659',.891,style='linen')
 def skin(t,b):
  a=2*pi*t
  edge=abs(b-.5)*2
  flat=.129+.014*exp(-((edge-.62)/.36)**2)
  slump=.029*exp(-((b-.5)/.157)**2)
  r=flat-slump
  width=.158+.013*sin(pi*b)-.016*edge**9+.002*sin(11*a+43*b)
  bump=.0013*cos(7*a+12*b)+.0011*sin(17*a+3*b)
  return V((x-.73+cos(a)*(width+bump),y-.55+1.10*b,z+.6305+r+(r+bump)*sin(a)))
 def wrapped(t,b):
  a=2*pi*t;bb=.181+.638*b+.0014*sin(a*4)
  return skin(t,bb)+V((cos(a),0,sin(a)))*(.003+.0007*cos(48*b+6*a))
 R.pin('长枕',R.sheet('长枕圆芯',skin,core,76,87,.003))
 R.pin('浅驼枕巾',R.sheet('长枕浅驼布套',wrapped,wrap,76,72,.002))
 for end in [0,1]:
  for n,offset in enumerate([0,.009]):
   R.thread('枕巾卷缝',[wrapped(i/84,offset if not end else 1-offset)for i in range(84)],.0024 if not n else .0011,hem,True,True)
  lip=[skin(j/84,end)for j in range(84)]
  R.thread('枕边包绳',lip,.0045,hem,True,True)
  sign=2*end-1
  center=V((x-.73,y+.583*sign,z+.759))
  def cap(t,b):return center.lerp(skin(t,end),sin(b*pi*.5))
  R.sheet('枕侧圆面',cap,core,78,12,.002)

