from prep import *
import re
s=ep/'story.json';f=ep/'filming.json';md=ep/'木头剑.md'
sd=read(s);fd=read(f);pd=read(pp);bd=read(z/'board.json')
def fixtext(a):return a.replace('一只脚才够到头一级。','他俯身去够那根木杆，双脚还稳稳踩在卧房地板上。').replace('声音从楼梯上传来。他猛地一回头。','声音隔着红门从楼下传来。他猛地一回头。')
sd['content']['text']=fixtext(sd['content']['text'])
md.write_text(fixtext(md.read_text('utf8')),'utf8')
fd['source_revision']=shot_pack.fingerprint({'content':sd['content'],'source_revision':sd['source_revision']})
for ps in pd['content']['scenes']:ps['source']=shot_pack.scene_revision(next(x for x in fd['content']['scenes']if x['id']==ps['id']),fd['source_revision'])
pd['source_revision']=shot_pack.fingerprint({'content':fd['content'],'source_revision':fd['source_revision']})
s1=pd['content']['scenes'][0]
for j in s1['groups']+s1['shots']:
 if j['id'].split('_')[-1] in ['st20','g8','st19','st21']:
  j['text']=re.sub('卧房右窗斜阳，浅棕旧木，.*?厚度只有两指。','',j['text']).replace('没有梯子、横档、台阶、金属扣、铜钮、拉环、凸台、额外木块和现代五金。','洞内唯有这一根立杆，保持空旷。全部机关藏在木板背面，外观朴素。')
for h in bd['scenes'][0]['shots']:
 if h['id'] in ['st1','st23','st24','st25','st2','st3','st4','st5','st6','st19','st20','st21','st22']:
  h['generationPacks']=[]
for doc in [s1,fd['content']['scenes'][0],sd['content']['text'].split('他走到红门前')[0],bd['scenes'][0]]:
 bad=re.findall('.{0,16}(?:铜钮|铁箍里|木梯|销脚|梯口|红剑柄|朱柄|红柄|铁销|头一级|铜孔|梯子|铜圆钮|黄铜).{0,16}',str(doc))
 assert not bad,bad[:5]
save(s,sd);save(f,fd);save(pp,pd);compact(z/'board.json',bd)
p=z/'audience.py';p.write_text(p.read_text('utf8').replace('flight_action_v1','flight_action_v2'),'utf8')
print('text clean')

