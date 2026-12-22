from check3 import *
from PIL import Image
from film3 import source
def cut(u,ss,path):
 f=root/source(u);ffcmd('-y','-ss',ss,'-i',f,'-frames:v',1,q/path);return Image.open(q/path)
if __name__=='__main__':
 test=run('gesture-aim');reg0=cases/'gesture-aim/before';contract=read(reg0/'input.json')['picture']
 orig=test['pixels'](reg0,'picture.png',contract)
 frame=cut('s2g2',7.32,'gesture.png');marks=dict(elbow=[510,329],palm=[657,295,703,315],target=[1211,350])
 assert not test['measure'](orig,contract)
 assert test['measure'](frame,marks)
 out=dict(original=dict(case='TC-0039',sha=contract['sha256'],matched=False),after=dict(file=rel(q/'gesture.png'),marks=marks,sha=sha(q/'gesture.png'),time=7.32,matched=True),note='人先定位画面右侧通客房的门和掌肘，程序复核横向分量。客人实际随手势右转，旁边的栏杆在左边。仅验证左右，不表示毫米级指向。')
 save(q/'gesture.json',out);print('gesture ok')

oldframes=cases/'prop-chroma/before'
ch=run('prop-chroma');a=read(oldframes/'input.json')
def tone(im,b):return ch['tone'](im,b)
compare={k:tone(ch['pixels'](oldframes,k+'.png',v),v)for k,v in a.items()}
marks={'handoff':(2.53,[688,564,721,592]),'later':(11.85,[654,635,690,667])}
for m,(ss,box) in marks.items():
 im=cut('s2g4',ss,m+'.png');compare[m]=tone(im,dict(body=box))
print(compare)
save(q/'bag.json',dict(values=compare,locations=marks,current=ch['consistent'](compare['handoff'],compare['later']),old=ch['consistent'](compare['reference'],compare['picture']),method='按原帧袋身区域比较绿红均值比，不包含皮肤和红绳。现版下楼时衣襟已经合拢，无法对看不见的袋身比色，另作人工核验。'))
