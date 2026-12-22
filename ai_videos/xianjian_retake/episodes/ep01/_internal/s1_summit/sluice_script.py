from sluice_assets import *
story=ep/'story.json'
sd,fd,pd,bd,policy=[read(vault/f.name)for f in [story,filming,pp,bp,reg]]
s=pd['content']['scenes'][0];fs=fd['content']['scenes'][0]
d={j['id'].split('_')[-1]:j for j in s['groups']+s['shots']}
aerial='两只黑靴一前一后同时踩稳同一柄银色长剑，剑尖朝右，红柄朝左，双膝一起屈伸，以身体侧倾和转腰带动剑身倾斜，不抬脚、不跑步。'
elder='罗刹鬼婆是梦里婶婶变成的八十岁凶恶鬼妪，保留宽颊、挑眉、旧发簪和交领，灰白乱发，脸颊下垂，层叠眼袋，额头深纹，尖獠牙，紫黑大袖。'
axis='始终从峡谷南侧看向北，所有人从画左往画右飞。画右前方只有逍遥和山崖，画左后方才是鬼婆。她落后六十丈，始终望向右方。只有离手的风刃能从左向右追上他。'
chase='逍遥腾空飞越万丈江谷，忽听背后尖啸，向左回眸。鬼婆在他来路上踏云追赶，咬牙抬起右袖。第一道紫黑风刃擦过他脚下，劈开云层，他双足压剑向上躲开。鬼婆眯眼瞄准更远处，第二道刃光从逍遥头顶越过去，削断右前方的岩檐。崩落的巨岩封住山口，瀑布中段还留有一处悬空的暗洞。他转腰一沉，穿过水幕飞进洞内。'
airspace='岩洞内是百丈高的地下峡谷。航线一直悬在半山腰，剑下隔着大片空气和层层岚气，最下方一线银色河流和瀑布底部远在六十米以下。近处没有地板、水面、平路或坡道。'
escape='他从半空飞出水幕，向右压弯，第一根擎天石柱贴着左肩扫过。立即反向左切，甩开第二道突出的岩脊。眼前又垂下一片钟乳石，他屈膝俯冲穿过石牙下方，回身拉升，远处透出亮缝。才绕出第三根石柱，一块巨岩突然从裂隙崩落，砸断原来的航线。他猛地侧身急闪，躲过巨石，剑尾却向外甩，剑身失控，斜擦弯道外壁溅出一溜火星。剑尖滑入壁缝，剑身骤停。这时两脚才离剑，他被惯性甩上旁边的窄岩台，踉跄撑住。'
echo='他踮脚去够嵌在侧壁的红剑柄，还差一寸，左后方响起一声熟悉的呼唤。'
latch='一颗黄铜圆钮固定在竖直黑铁插销顶端，铁销穿过床脚上的两个铁箍，销脚伸入暗门边缘嵌平的铜孔。'
level='床旁的方形翻板就是房间原有的木地板，合拢时只有细缝，板面与四周齐平，木纹对齐。打开后仅有向下的梯口，洞口四边都和脚下地板齐平，无凸台、围框、木块或台阶。'
beats={
'st24':('身后两击',chase,axis,'平行侧跟，回望切成同轴侧脸，用横贯画面的刃光连接追兵和猎物。'),
'st25':('连避三险，失手擦壁',escape+echo,airspace+aerial,'从斜上方俯见深渊，随剑绕柱，以近处石牙带出速度。先见落石，再见侧闪，最后在侧面看清剑被卡住。'),
'st6':('床脚的响动','他按了一下床沿。床脚晃了晃，铜钮在铁箍中轻轻一跳。他抬眼赖起床来。',latch,'视线从床沿落到一闪的铜钮，随即切回他找借口的表情。'),
'st19':('提销开门','他听楼下脚步远去，捏住床脚的铜钮往上一提。销脚脱离锁孔，他从板缝里抠起暗门，俯身一笑。',latch+level,'特写跟销脚上移，再抬高机位看清方形梯口。'),
'st20':('才想溜就被喊住','他刚要下去，楼下一声李大侠，他肩头猛地一缩，回头望向红门。',level,'俯拍木梯，切到他仰头听声。'),
'st21':('压平落锁','他应声退回来，把暗门轻轻按平，拇指压下黄铜钮，铁销滑进铜孔，喀嗒一响。手再按了按，床终于稳了。',level+latch,'贴着地板看板缝合拢，切到销脚入孔，跟手停住半拍。')}
def setup():
 for scene in [fs,bd['scenes'][0]]:
  for j in scene['shots']:
   k=j['id']
   if k not in beats:continue
   point,t,block,cam=beats[k]
   j.update(action=t,beats=t,point=point,blocking=block,camera=cam)
   if k in ['st19','st20','st21']:j['props']=['p3','p4']
   if 'adaptation'in j:
    j['adaptation']=point
    for x in j['sourceLinks']:x['label']=x['label'].replace('床脚木楔','床脚铜钮插销')
 oldtext=sd['content']['text'];outtext=(vault/'木头剑.md').read_text('utf8')
 for idx,sub in [(0,'天刚亮，逍遥一跃踏上飞剑。云海下，群峰像从水里浮了起来。\n\n'+elder+chase+'\n\n'+escape+echo),(1,'他还怕她不信，伸手又按了一下。床脚果真晃了晃，铁箍里一颗铜钮叮地一响。'),(2,beats['st19'][1]+'下面有几级窄窄的木梯。'),(3,beats['st21'][1])]:
  line=next(t for t in oldtext.splitlines()if t.startswith(['余杭，天刚亮。河埠','他还怕她不信','李逍遥竖起耳朵听了听','李逍遥抽回脚'][idx]))
  assert line in outtext
  oldtext=oldtext.replace(line,sub,1);outtext=outtext.replace(line,sub,1)
 sd['content']['text']=oldtext
 return outtext
def add(key,path,role,use):
 assert path.is_file(),path
 proxy=delta/'proxy'/path.stem;(proxy/'upload').mkdir(parents=True,exist_ok=True)
 shutil.copyfile(path,proxy/path.name)
 upload=sha(proxy/shot_pack.upload_copy(proxy,dict(file=path.name,kind='image',tag='@图片1')))
 assert sha(path)not in policy['review']
 policy['allowed'][sha(path)]=[use]
 policy['assets'][rel(path)]=dict(sha256=sha(path),upload=upload,use=use,bindings=[[key,role]])
 return dict(key=key,path=rel(path),role=role,kind='image')
def update():
 outtext=setup()
 repo={r['key'].split('_')[0]:r for j in s['groups'] for r in j['refs'] if r['kind']=='image'}
 repo.update(c40=add('c40_罗刹鬼婆',woman,'罗刹鬼婆定妆','identity'),bg90=add('bg90_玄岩深洞',ravine,'场景净景','plate'),p3=add('p3_床脚铜钮插销',pin,'道具定型','prop'),p4=add('p4_地板暗门',door,'道具定型','prop'),bg3=add('bg3_密道开启',flat,'场景净景','plate'))
 face=d['g8']['text'].splitlines()[4]
 vista='实景拍摄的古装仙侠电影，巨大峰林上空。晨光从画左射入，青灰湿岩，金色云雾。速度真实，风压吹动衣袖。'
 def change(k,ids,t,sound=''):
  j=d[k]
  refs=[repo[key]for key in ids.split()]
  if sound=='same':
   refs.extend([r for r in j['refs']if r['kind']=='audio'])
   sound=j['text'].split('\n声音：')[-1]
  j['refs']=refs
  j['text']='\n'.join(j['text'].splitlines()[:3])+'\n参考：'+'、'.join(chr(96)+r['key']+'=>@'+chr(96)for r in refs)+'\n'+t+'\n声音：'+sound
  assert not shot_pack.model_problems(j,'seedance2.5'),(k,shot_pack.model_problems(j,'seedance2.5'))
 silent='无对白、音乐、文字、字幕和水印。'
 change('g2','c1 c1B bg89 p26 c40',face+vista+axis+elder+aerial+'\n表演：'+chase+'保持同侧运动轴。先用大全景交代左后追兵和右前猎物，再切逍遥回望的反应，追兵出手用朝右的三分之二侧脸，刃光出画右。远景看见两人之间的距离和巨岩的尺度。最后只跟随男青年穿过瀑布，追兵留在远处云海。','高空长风，袖口爆响，第二击打碎岩檐，水声接近。'+silent)
 change('st24','bg89 c40',vista+elder+'画中只有鬼婆一人，她在半空中飞行，身体在画左，鼻尖和视线始终指向画右的画外目标，云峰向左急退。摄影机在她左前平行跟拍，锁住右向的三分之二侧面，看清一双眼睛。她颊肉颤动，一侧上唇掀出獠牙，右袖往画右一甩，一道暗紫风刃飞出画右。她抬眉，瞳孔往右上偏了半寸，第二掌朝更远处劈出第二道风刃。全程不反打，不越轴，保持人物年老、凶恶和追击的压迫感。','两次裂帛般的破空声。'+silent)
 travel=face+airspace+aerial+'青灰色湿崖，左后方金色晨光，速度快而连贯，红发带随风拖向身后。摄影机从右后上方紧跟，前景巨石迅速掠过，远处云海缓慢移动，深谷中可见长长的瀑布，始终让观众看到剑下的落差。'.replace('红发带','米白发带')
 change('g3','c1 c1B bg90 p26',travel+'\n表演：'+escape+echo+'闪避成功至少两次后才出现突发落石。只拍逍遥一人，呼喊来自画外。','same')
 change('st25','c1 c1B bg90 p26',travel+'先以高空中远景一镜跟飞，连续两次左右倾剑避让。转出遮挡后才看到落石。切到侧全景看他失去平衡，斜碰侧壁，撞击前航线一直沿着岩壁延伸。\n表演：'+escape,'穿过石柱时风声左右交替，近距离落石爆响，急促的金属擦石声、剑鸣。'+silent)
 for k in ['st5','st6','g4']:
  j=d[k];t=j['text'].split('\n声音：')[0].split('\n',4)[4].replace('木楔松出来一点','床脚插销上的铜钮在铁箍里轻轻一跳')
  change(k,' '.join(r['key'].split('_')[0]for r in j['refs']if r['kind']=='image'),t,'same')
 roomlook='卧房右窗斜阳，浅棕旧木，床柱在画左，方形暗门向右展开。'+level
 change('g8','c1 c1B p4 bg3 p3 bg28 p5',face+roomlook+latch+'图三是合上时的地板，图四是同一位置开启后的木梯，图五是床脚细节。只有青年一人在房间，婶婶始终在楼下画外。用俯拍中景同时看清脚下地板、薄板和梯口，厚度只有两指。\n表演：'+beats['st19'][1]+'俯身向梯口低语。'+beats['st20'][1]+beats['st21'][1]+'他转身走向红门，顺手把店巾搭上肩头。','same')
 metal='真人古装片微距实拍，暖色晨光，镜头固定在床脚，保持第一张实物的铁箍、黄铜球钮和铜孔三者上下垂直。'+latch+'镜头只拍一只从右边入画的青年右手，米白衣袖，五指自然。机位固定，完整看清圆钮和销脚之间的刚性联动，床柱和地板静止。'
 change('st19','p3 p4',metal+'起初铁销已插进地板铜孔。先静止一秒。拇指和食指捏住金色球钮，向上直提三寸，铁杆在两个固定铁箍中向上滑动，销脚离开锁孔，露出空孔。手不松开，停在高处。','衣袖摩擦，金属滑动一下，轻响。'+silent)
 change('st20','c1 c1B bg3 p4',face+roomlook+'方形洞口已经打开，只有他一人。'+beats['st20'][1]+'镜头最后俯拍，只见他单手缓缓放下那块薄地板，直到与四周连成一个平面。','same')
 change('st21','p3 p4',metal+'开始时铁销已经提起，销脚悬在铜孔正上方。拇指按下黄铜圆钮，整根铁杆沿固定的两个铁箍向下滑动，销脚进入孔底。手松开退出画面。最后停在第一张图里的闭锁状态一秒。','一下金属卡入声和短促木响。'+silent)
 fd['source_revision']=shot_pack.fingerprint({'content':sd['content'],'source_revision':sd['source_revision']})
 for ps in pd['content']['scenes']:ps['source']=shot_pack.scene_revision(next(c for c in fd['content']['scenes']if c['id']==ps['id']),fd['source_revision'])
 pd['source_revision']=shot_pack.fingerprint({'content':fd['content'],'source_revision':fd['source_revision']})
 for f,obj in [(story,sd),(filming,fd),(pp,pd),(reg,policy)]:
  assert sha(f)==sha(vault/f.name) or read(f)==obj
  if read(f)!=obj:save(f,obj)
 (ep/'木头剑.md').write_text(outtext,'utf8')
 compact(delta/'board.json',bd)
 print('updated',stamp())
if __name__=='__main__':update()

