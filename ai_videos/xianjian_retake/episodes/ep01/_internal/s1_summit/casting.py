from setup import *
def get(c,k):
 return next(t for g in c['groups']for t in g['cards']if t['id']==k)
def props(f,label):return dict(label=label,path=rel(f))
def update(f,s):
 back(f)
 f.write_text(s,encoding='utf8',newline='\n')
def cast():
 obj=read(cc);links=read(nav)
 x=get(obj,'c1');z=get(obj,'c34');d=get(obj,'drealm')
 x['summary']='X48 B · 二十二岁。眉梢略挑，眼睛自然睁开，眼下肤色干净。逗婶婶时先挑一边眉，嘴角才带笑。肩背结实，腰窄，马尾系米白布带，米麻短衫配黑色护腕和宽腰封。'
 x['evidence']='用 B 版中性正脸对照眼神，正侧背对照体型和衣层。原试镜保留，供听声和对比。'
 x['images']=[props(mug,'X48 B · 中性正脸'),props(front,'X48 B · 正侧背'),props(eye/'X48B.png','X48 B · 选角近照')]+[i for i in x['images']if i['path']not in (rel(mug),rel(front),rel(eye/'X48B.png')) and i['label'].startswith('X48 · 选角原照')]
 x['audition']['label']='X48 · 前版试镜 · 声音沿用'
 x['studies']['note']='已选 B。上方对比只供审看。正式拍摄使用单独核定的 B 版三视图与中性正脸。下方竖屏试镜是改眼神之前的版本。'
 z['studies']['note']='已选 A。下方转身试镜对应 A。B 和 C 及各组表情都保留供对照，早期分镜沿用原造型。'
 z['summary']=z['summary'].replace('ZL10 ·','ZL10 A ·')
 links['casting']['c1']['label']='李逍遥 · 已选 X48 B · 历次选角'
 links['casting']['c34']['label']='赵灵儿 · 已选 ZL10 A · 历次选角'
 d['summary']='崖边起飞，谷底江面细如银线。两道风刃把逍遥逼到瀑布边。洞道急弯，侧面石缝绊住飞剑。'
 d['evidence']='游戏原片 3.AVI 的梦境。改编增加两次追击、崩岩和瀑布，低角度晨光从左照进洞内。'
 d['images']=[props(f,label)for f,label in zip(outdoor,['崖边起飞','穿越峡谷','瀑布洞口','岩洞急弯'])]+[dict(label='旧版 · '+item['label'],path=item['path'])for item in d['images']if item['path']not in set(map(rel,outdoor))and not item['label'].startswith('旧版')]
 compact(cc,obj);compact(nav,links)
 xmd=ch/(ch.name+'.md')
 s=back(xmd).read_text(encoding='utf8')
 s=s.replace('## 定妆 X48','## 定妆 X48 B').replace('[全身定妆](c1_李逍遥.png)　[正侧背](views/c1_李逍遥_views.png)　[7 秒试镜]','[中性正脸](_internal/recast_X48/B_selected/identity.png)　[正侧背](_internal/recast_X48/B_selected/X48B_views.png)　[前版试镜]').replace('笑起来先扬眉，眼睛跟着弯起来，嘴角有浅梨涡。','眼神明亮，眼下保持正常肤色。嘴角浅笑时眉梢轻挑，能看清目光。')
 update(xmd,s)
 zmd=assets/'characters/c34_赵灵儿/c34_赵灵儿.md'
 update(zmd,back(zmd).read_text(encoding='utf8').replace('已选 ZL10 是 A 版的原型。表情与新造型只供选角审看。B、C 暂不替换已选造型。','已选 ZL10 A。B、C 以及六组表情保留供选角对照。'))
 save(work/'cast.json',dict(at=stamp(),actor=read(actor/'decision.json'),second={'choice':'ZL10 A','photo':z['images'][1],'audition':z['audition']},plates={rel(f):sha(f)for f in outdoor}))
if __name__=='__main__':cast()

