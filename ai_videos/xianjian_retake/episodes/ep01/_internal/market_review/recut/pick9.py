from context9 import *
cfg=[
(7,3,4,'bg33','灶边的叹气','静物极近景。窗光照着同一口旧铁锅的蒸汽，木锅盖在灶的右边。白雾间露出后面窗格。机位始终很近，轻轻向前，上方不见人，台面没有钱。木柴轻响，隐约有一声凳脚挪动。'),
(8,5,5,'bg21','离井台几步','低机位从青石路面看向柳树下，井台的石头只露在左前角。唯一的路人是一个普通跑堂，镜头始终只到他小腿中段，浅米袍角、深棕布裤、旧黑布鞋。他从近处往远处走，背对镜头沿石板路向树走四步，最后脚步放缓，在树旁停住。阳光下影子跟着他，后方隐约洗衣声，画面没有其他脚。'),
(9,8,5,'bg39','绳影','晒场树影下的一个跳绳细节。固定侧面超低机位，全片只看红衣小娃娃的灰蓝布裤裤脚和朱红小布鞋，脚尖朝右，双脚并着。长麻绳由画外两端的人同步摇动，平缓完成两次跳跃，先有麻绳落在脚尖前的轻响，再一起跃起，单根绳子从鞋底与地面之间甩过，双脚在原地同时落回泥地。最后绳子在脚前停下来。正常速度，鞋子上方仅见裤脚，始终没有脸和其他人。'),
(10,1,5,'bg45','锄头与菜畦','土里有几株绿苗，沾着露水。仅拍锄头和田地，铁锄带着松土落下一次，翻开一小片湿土，旁边的叶子轻轻颤动，锄刃停在土里，木柄斜靠画面右上缘外。一双褐色粗布鞋远处虚化，镜头贴着土层，浅景深，轻微的泥土摩擦声和远处鸟鸣。'),
(11,4,4,'bg39','话说到甜粥','庭院桌边极近景，晒在浅竹匾里的一层细长红辣椒。画左一截浅蓝色粗布袖口下，拿着单独一根红辣椒的少女右手把它轻轻放回匾里，手自然收回，窗格树影随风摇动。手指与辣椒受力自然。全程在院外，焦点只在红辣椒和竹篾上，只有手和衣袖进入画面，画面没有锅勺碗或食物幻影。'),
(14,7,6,'bg9','船已离岸','河埠上成年人的主观视角。相机沿水面轻跟一条刚离岸的低矮乌篷渔船，前景是空着的木桩和湿润的石阶，画面中景一位斗笠船夫背向观众，竹篙一推，船身从近处向右前方的河心远去，船尾拖出真实水纹，岸和船之间的距离明显变大。停在空荡荡的水面，船上一切人脸都很远，浅金色晨光，水波和木桨声。'),
(16,5,6,'bg41 p21','称够一斤','古代菜市木水果摊，横构图特写，木案上有一架老式小杆秤，重点是垂下来的浅铜秤盘。盘里是一个敞口的米色粗布兜，兜里并排放着三只相同的红苹果，大小合适，总计约一斤。挂着布兜的秤盘轻轻上下晃，达到平衡。穿暗蓝灰碎花布袖的年长摊主用一只手拎起布兜两边的布提手，三只果子始终在同一兜里，布兜带着果子离开秤盘移到画左，空盘一晃。画面稳定只见秤和买卖动作，不拍人脸，没有文字数字也没有钱币。')]
def write9():
 getmodel(rd)
 old=read(pp); refs=srcs();merged=copy.deepcopy(old);aud=[];imgs={};pins={};changes={};keys=[]
 for n,st,seconds,tags,beat,act in cfg:
  name=f'ep1_s{n}_st{st}';keys.append(name)
  shot=next(z for z in merged['content']['scenes'][n-1]['shots']if z['id']==name)
  rf=[refs[t]for t in tags.split()]
  prompt=f'{name}\n时长：{seconds}秒\n比例：16:9\n参考：'+ '、'.join(chr(96)+v['key']+'=>@'+chr(96) for v in rf)+'\n古装实景电影实拍，余杭小镇清晨，浅金侧逆光，旧木棕色低饱和，光影自然。参考图仅约束实物和环境。\n一个连续镜头，不切换，不叠化。'+act+'\n全段无人说话，只有同期自然环境和动作音。无配乐，禁止字幕、文字、水印、特效和慢动作。'
  shot.update(text=prompt,refs=rf,duration=seconds)
  changes[name]=dict(beat=beat,action=act,scope='单镜空镜或细节补拍，原组保留对白与人物表演。',seconds=seconds)
  assert not shot_pack.model_problems(shot,'seedance2.5')and not shot_pack.shot_problems(ep,dict(shot,scene='s'+str(n))),name
 if not (rd/'before'/'prompts.json').exists():save(rd/'before'/'prompts.json',old)
 if merged!=old:
  assert read(pp)==old;save(pp,merged)
 for key in keys:
  assert not shot_pack.run(ep,key,True,False);assert not shot_pack.run(ep,key,False,False)
  p=pack6(key);m=read(p/'manifest.json')
  assert not reference_use.inspect_pack(root,ep,p,m)
  pins[key]=sha(p/'manifest.json')
  for x in m['refs']:imgs[x['key']]=(x['key'].split('_')[0],p/x['upload'])
  aud.append((p/'prompt.txt').read_text('utf8'))
 save(rd/'keys.json',keys);save(rd/'inserts.json',changes)
 pics=panel(list(imgs.values()),rd/'locations_',340,191,3,9)
 lines=read(w7/'cut/edl.json')['cues']
 brief='EP02《我也会去》独立审看。上一集酒客约好传剑，少年被婶婶叫住。以下为已听审的原片对白顺序和这次局部补拍稿。S7 收钱后切灶台才站起出门。S8 逍遥在两位妇人交谈时走开，在树边听到仙丹，先拍停步。S9 香兰没说出口，小虎约掏鸟窝，逍遥看他的反应中带一下井边的话。童谣在场外延续到锄头，孩子回话时已停止摇绳。S10 丁伯的孝顺叮嘱留在田边，重复说找工作的部分可精简。S11 用辣椒细节承接打趣。药铺听见的是记忆，出门遇见香兰正式相邀。S14 买不到虾时船已离岸，沿街找下一个船家。S16 称好一斤果才拎走，保留摊头和河口立誓，用船尾水波收束。下一场沿岸继续打听。\n'+'\n'.join(x['key'][4:]+' '+x['speaker']+' '+x['text']for x in lines)+'\n'+'\n'.join(aud)
 save(rd/'precheck.json',dict(brief=brief,images=[rel(f) for f in pics],refs={rel(f):sha(f)for f in [*pics,w7/'cut/edl.json',rd/'inserts.json',pp,*[pack6(k)/'prompt.txt' for k in keys]]},packs=pins))
 print('prepared',len(keys),sum(x[2]for x in cfg))
if __name__=='__main__':write9()
