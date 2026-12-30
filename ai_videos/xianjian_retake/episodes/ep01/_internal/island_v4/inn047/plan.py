from select_inn import *
from pathlib import Path
import shutil
D=E.parents[1]
def rel(p):return p.relative_to(R).as_posix()
A=I/'inn046'
C=I/'rim/finish'
FIRST,LAST=3390,3427
LO,HI=116,143
def input_plan():
 take=rd(I/'angles/native/edit.json')['sources'][2]
 assert sha(S)==take[4] and sha(V)==rd(A/'verified.json')['sha']==Q['sha256']
 assert Q['items'][51]['shot']=='s2_st5'
 save(B/'decision.json',dict(instruction='修正 S2 st5 黑衣人闪现张嘴无声。',version=sha(V),frames=[FIRST,LAST],reason='原先借用 st12 第104帧起的发话尾部，迎客同期声不含首领对白。原全景有重复首领。',source=rel(S),sha=sha(S),inclusive=[LO,HI],treatment='同一原条闭口段放慢至37帧，保持原反打朝向及原生1280×720，不动前后切点和音轨。保留首领观察逍遥的意图，检查切入第一帧和切出最后一帧。',scope='限本机已有素材的后期审看，未授权对外发布或锁片。'))
 si.grid('proposed',[(V,[3370,3389]),(S,[116,120,125,131,136,143]),(V,[3427,3438])],300,5)
 p=B/'proposed.jpg';sheet=cv2.imread(str(p))
 for j in range(2,8):
  y=169*(j//5);x=300*(j%5);sheet[y:y+169,x:x+300]=cv2.flip(sheet[y:y+169,x:x+300],1)
 cv2.imwrite(str(p),sheet)
 cap=cv2.VideoCapture(str(S));cap.set(1,LO);pics=[]
 for k in range(LO,HI+1):
  ok,f=cap.read();assert ok
  a=cv2.flip(f,1)[180:444,610:990]
  pics.append(cv2.resize(a,(188,132),interpolation=3))
 cv2.imwrite(str(B/'silent.jpg'),np.vstack([np.hstack(pics[j:j+7])for j in range(0,28,7)]))
if __name__=='__main__':input_plan()

