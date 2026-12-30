from fields import *
for key,(srcname,head,span,speed,hi)in B.items():
 x=src(srcname)[round(A*head):round(A*(head+span))]
 sec=int(volume(x).argmax())*.02
 print(key,srcname,round(head,2),round(db(getpeak(x))),round(sec,2),flush=True)
 if getpeak(x)<.0005:print('CHECK',key,flush=True)
