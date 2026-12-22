from prep import *
import copy
t=z/'natural';t.mkdir(exist_ok=True)
v=read(t/'videos.json')
source=read(z/'scope.json')
for fn in [reg,pp,drama/'production_checklist.json',drama/'production_checklist.md']:
 dest=t/('first_'+fn.name)
 if not dest.exists():shutil.copy2(fn,dest)
pd=read(t/('first_'+pp.name))
pol=read(t/('first_'+reg.name))
d=pd['content']['scenes'][0]
linen=z/'linen.png'
role='同一造型背面湿布衣摆'
key='c1L_粗布背影'
q=t/'proxy';(q/'upload').mkdir(exist_ok=True,parents=True)
shutil.copy2(linen,q/linen.name)
dg=sha(q/shot_pack.upload_copy(q,dict(file=linen.name,kind='image',tag='@图片1')))
assert sha(linen)not in pol['review']
pol['allowed'][sha(linen)]=['identity']
pol['assets'][rel(linen)]=dict(sha256=sha(linen),upload=dg,use='identity',bindings=[[key,role]])
place='真人外景武侠电影，一镜到底。真实的自然风光摄影，有重量的真人特技表演。第四张照片提供从近到远的环境、光和空气，直接在这处自然山水中拍摄。现实世界的岩石经年水蚀、苔藓斑驳，水雾深浅不一。薄薄的逆光透过发丝，光线落在真实成年人的皮肤和布料上。机位有重量，运动中存在自然的曝光拖影和焦点转移。银幕上的人、物和山水外观全都来自实拍定妆照。第一张给演员身形服装，第二张给脸，第三张给整把剑。'
tunic='衣着尤其看最后一张背面实拍：穿到膝上的薄麻布短袍，黑色布腰封下垂着一整片连续的浅褐麻布，风在柔软的布面吹起细碎纵褶。打湿后薄布贴腿。腰后空空，绝无系带、尾巴、硬条、分节挂件。马尾是松散的上千根黑发，发带轻薄。'
move='动作预演视频仅作动作时序表，沿用机位轨迹、人物站位和速度。所有造型、体形、山体轮廓、布料运动、景深都从实拍重新演绎。全程保留真实外景摄影，不做游戏或三维渲染。青年两只黑色靴子一前一后实实压住一把长剑，剑柄朝后，双膝不断调重心。墨青缠柄，旧铜剑格，短青穗。'
outside='第五张是追来的银发老妪，鬓角碎发随风拂动，暗紫衣袍迎风翻卷，双腿收在裙内。她不借助任何东西，只靠自身凌空飞，始终从背后攻击。两段预演首尾相连，第二段紧接第一段的出掌，动作只发生一遍。开头松林是天然野生的疏松长松针。'
inside='紧接上个镜头穿出水帘，峡谷中段悬空飞行，谷底在数十丈深处。洞壁是整片自然水蚀石灰岩，湿润，分布细小的天然裂纹，远处瀑布一缕缕落入深渊。侧光照到半湿的后背。镜头能感到掌心撑地时的冲击。'
for j in d['groups']:
 k=j['id'];a=k.endswith('g1')
 if not a and not k.endswith('g3'):continue
 packdir=pack(k)
 assert sha(packdir/'manifest.json')==source['packs'][k]['manifest']
 ref=j['refs'];ref.insert(next(i for i,vv in enumerate(ref)if vv['kind']=='video'),dict(key=key,path=rel(linen),kind='image',role=role))
 for v0 in ref:
  if v0['kind']=='video':v0['path']=rel(t/Path(v0['path']).name)
 oldtxt=j['text']
 action=oldtxt.split('表演：')[-1].split('\n声音：')[0]
 description=place+tunic+move+(outside if a else inside)
 if a:action=action.split('崖边松针')[0]+'第一掌带动飞散的水雾，第二掌削开岩檐，碎石随之崩落。画面在镜头完全没入水中时结束，不再出现任何人脸。'
 else:action=action.split('最后一次')[0]+'剑尖咬进侧壁后双脚才脱离。落地时，膝盖和手先承重，衣摆落回大腿。呼喊来自梦外。'
 j['text']='\n'.join(oldtxt.splitlines()[:3])+'\n参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in ref)+'\n'+description+'\n表演：'+action+'\n声音：'+oldtxt.split('\n声音：')[-1]
 assert not shot_pack.model_problems(j,'seedance2.5')
if sha(pp)!=sha(t/('first_'+pp.name)):assert read(pp)==pd
save(pp,pd)
compact(reg,pol)
print('ready for sync')

