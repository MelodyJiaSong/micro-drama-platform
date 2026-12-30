"""Run under Blender 5.2. Build the EP03 movement study from the existing white stunt rig."""
from pathlib import Path
base=Path(__file__).absolute().parent
source=(base/'ovalopen.py').read_text('utf8')
def change(a,b):
 global source
 assert a in source,a
 source=source.replace(a,b,1)
def install(start,stop,name):
 global source
 a=source.index(start);b=source.index(stop,a)
 source=source[:a]+(base/(name+'.py')).read_text('utf8')+'\n'+source[b:]
change("A=U/'open42'","A=U/'flow48'")
change('fps=24;N=1008','fps=48;N=2016')
change("def at(t,keys):","def ease_old(t,keys):")
install('def vec(t,keys):','def weight(t,','grovelines')
install('def footprint(t,n):','frame_log=[]','grovewalk')
install('def reach(t):','def hinge(','grovearms')
# Original shoulder slope and sternum timing, before solving contacts in the new skeleton.
change("def actor(t,f):","def estimate(t,f):")
change("plant=loc(t-.045)*.3+loc(t+.09)*.42+loc(t)*.28","plant=loc(t+.029)")
change("hip=plant+Z*(.884-sag+.008*breath+.17*(LF[2]+RF[2]))","hip=plant+Z*(.882-sag+.007*breath+.115*(LF[2]+RF[2]))")
change('.45*(RF[2]-LF[2])','.34*(RF[2]-LF[2])')
change("hiprot=waistyaw@", "hiprot=rot(twist(t))@waistyaw@")
change("chest=Q(V((0,1,0)),radians(lean))", "chest=Q(V((0,1,0)),radians(lean+runlean(t)))")
change("rot(syaw)","rot(syaw+.79*twist(t-.043))")
change("segment('body',hip,hip+Z,f,hiprot);segment('back',spine,spine+Z,f,lumbar);segment('chest',sternum,sternum+Z,f,chest)","")
change("segment('head',neck,neck+Z,f,head)","head=rot(gaze(t))@head")
source=source[:source.index("  segment(n+'3'")]+source[source.index("  # Transfer the observed"):]
change("segment(n+'0',collar,upper,f)","log[n+'clav']=list(upper-collar)")
change("target=aim.lerp(p[15]-p[13],.26*(1-active)*(1-wind))","target=aim.lerp(p[15]-p[13],.135*(1-active)*(1-wind)*(1-run(t)))")
change("target=target.lerp(V((-.306,.13,-.176)),min(1,attack+.85*dodge))","target=target.lerp(V((-.306,.13,-.176)),min(1,attack+.85*dodge))\n   target=target.lerp(V((.084+.269*swing(t),.078,-.227+.10*swing(t))),run(t)*.93)")
install("  a=bone_size(n+'1');","def degreesafe(","grovesolve")
install('cam.data.lens=40','def arc(t','grovecams')
# All actions share the master clock. Each edit cuts on a move, never in place of a contact.
change("e=actor(t,f);lens(t,f)","e=actor(t,f);lens(t,f)")
change("s=ss*(1+.027*sin(9*t+phase))","s=ss*(1+.013*sin(6*t+phase))")
change("Q(Z,.454+.166*sin(7*t+phase))","Q(Z,.335+.124*sin(4.3*t+phase))")

change("(12.86,.921,-.357,.09)","(12.86,1.199,-.287,.172)")
change("(16.967,1.139,-.634,.12)","(16.967,1.474,-.825,.16)")
change("1.034,-.35,.33","1.186,-.281,.39")
change("1.113,-.599,.34","1.405,-.794,.36")
change("(7.86,-.351,-.586,0),(8.60,-2.265,-.669,.224),(9.225,.226,.916,0)","(7.86,-.321,-.911,0),(8.60,-2.354,-.995,.168),(9.225,.226,.705,0)")
change("(15.952,-.39,.117,.056)","(15.952,-.427,.315,.046)")

change("h=loc(t);point(shadows[3]","h=V(frame_log[-1]['hip']);point(shadows[3]")
change("for j in range(N):\n animate", "prepare()\nfor j in range(N):\n animate")
change("for t,name in [(0,'Path')","for t,name in [(0,'Path')")
change("bp.ops.object.select_all(action='DESELECT');bp.ops.wm.save_as_mainfile(filepath=str(A/'Clay.blend'),compress=True)", """bp.ops.object.select_all(action='DESELECT')
def backdrop():
 import bpy as b,random
 sc=b.context.scene
 exec((I/'ovalrim.py').read_text('utf8').split('random.seed(154)')[1].split('sc.frame_set(1)')[0],dict(b=b,random=random,sc=sc))
random.seed(154)
backdrop()
sc.frame_set(1)
bp.ops.wm.save_as_mainfile(filepath=str(A/'Run.blend'),compress=True)""")

# A final top-level build, leaving the previous versions and the submitted reference set intact.

import sys
if 'dry'in sys.argv:
 source=source.split('def arc(t')[0]+'''def segment(*a):pass
def point(*a):pass
prepare()
for j in range(N):actor(j/fps,j+1)
(A/'dry.json').write_text(json.dumps(frame_log),encoding='utf8')
'''
exec(compile(source,'Grove • motion redraw','exec'))
