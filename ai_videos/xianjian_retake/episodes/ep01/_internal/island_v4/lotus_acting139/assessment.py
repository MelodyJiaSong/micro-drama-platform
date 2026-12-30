from inventory import *
import re
rg=read(e/'_internal/reference_use.json');z=read(p/'ep03_lotus_take139/preview.json');recent=read(u/'links.json')
currentPlan=read(u/'source_map.json')
assert currentPlan['rows']==rows and z['sha256']==sha(z['video'])==read(u/'verified.json')['sha256']
oldBudget=read(w/'delivery.json')['B']['budget']
hot={n for n in range(1,71)if clips[n-1]['key']in {k for group in oldBudget['proposed']for k in group['shotKeys']}}
assert hot=={14,15,23,24,25,34,35,37,41,42,46,47,49,56}
result=[];history={};beforeGroups=set()
for n in range(1,71):
 prev=cgrp[n]
 if n in hot:
  beforeGroups.add(prev['id'])
  assert any(t['sha256']in rg['review'] for t in prev['inputs'])
  history[prev['id']]=[dict(path=t['path'],sha=t['sha256'],role=t['role'],referenceUse='preview-only')for t in prev['inputs']if t['sha256']in rg['review']]
 r=R.get(n)
 if n in removed:op='删镜'
 elif n in (46,56):op='原条合成'
 elif n==49:op='借用落石'
 elif n==37:op='替换镜号和画面'
 elif n in (16,18,19,21,60):op='衔接合成'
 elif r['revision']!='134B':op='重新选条'
 elif 'grade'in r or 'inserts'in r:op='重新取景'
 elif ct[n-1]!=tuple(r['frames']):op='调整出入点'
 else:op='沿用'
 rec=dict(oldOrdinal=n,oldKey=clips[n-1]['key'],previousGroup=prev['id'],oldFrames=ct[n-1],previousPrimary=n in hot,action=op,oldLink=recent['prior'][str(n)],reason=(removed[n] if n in removed else r['reason']))
 if r:
  t=z['items'][r['index']-1]
  assert t['key']==r['key']and t['t']==loc(n)/24
  rec.update(key=r['key'],link=recent['points'][str(n)],clip=r['timeline'],actualGroup=r.get('sourceGroup',r['group']),ordinal=r['index'],note=t['note'])
 result.append(rec)
assert len(beforeGroups)==13
oldStatus=Counter(z['action']for z in result if z['previousPrimary'])
assert oldStatus==Counter({'重新选条':8,'原条合成':2,'删镜':2,'借用落石':1,'替换镜号和画面':1})
# Shot-level review of the matched visual and acting beats. Screening comments, no release approvals.
def inspect(idx,texture,performance,action):
 for n in idx:
  assert 'visual' not in result[n-1]
  result[n-1].update(visual=texture,acting=performance,followup=action)
inspect([1,2,3],'树根和近处湿土有纹理，枝外的水面仍偏匀。','先喘气回望，再冲出林子，人物动机需靠前文。','保留开头的逃跑节奏。不要在叶路机位先展示后面有像的空堤。')
inspect([4,5,6],'青叶还有均匀的大叶脉。已避开俯拍的短柱和脚距突然改变。','伸脚试压后先找平衡，最后一拍不反复展开胳膊。','看鞋底压水时是否有承重。')
inspect([7,8,9,10],'足下青叶表面偏光滑，边缘水纹仍可认。','发现没沉的脸部反应缩至 21 帧。后半句跟着再次试压，避免长时间僵住。','嘴形只核对可见帧，走动中的笑意偏弱。')
inspect([12,13],'平台与结尾用同样的四格。','首次试砖后向下看，反应镜较短。','留意观众能否记住这次没有反应的方砖。')
inspect([14,15,16],'用蹲下、叶缘和同场石台代替原模型水面，铜叶仍偏硬。','靴尖在叶缘时还蹲着，再见全身已经直起，脚靠近了叶心。原条没拍连续起身。','高优先。侧面同框拍到一脚留台、一脚试压、后脚离地和手臂找平衡。')
inspect([17,18,19,21],'避开俯拍大半画面，花瓣按位置接续。石柱与薄荷叶上仍有少量规整感。','先看水流，转头再说话。保留 M020C 的全段原声同步，靠岸前仍略仰头。','核对惊叹时仰头的幅度、右手位置和脚下花瓣。')
inspect([22],'石像近景和已校比例的人像全景同源，湿台可见反光。','在石像特写期间登台，转头朝像。实际落脚未正拍。','保留校正后的 31 帧，避免再次误用原条的人物比例。')
inspect([23,24,25,26],'第一尊的底座、石靴、短柱数量仍有差异。落锤后裁近石甲和水花。','先仰视、回想嘱咐、抽锤再发力。握法转换在画外，包与剑的可见性不一致。','高优先。取锤和第一击用同一条，保持石像脚下八角底座与布包不变。')
inspect([28],'树下堤岸已收近，夸张的叶子和规整方柱仍可见。','跑入、跨步、敲击、碎落明确。弃用了没有击中就自动倒下的备选。','如拍，保留冲入后一锤，不再用高机位看全池。')
inspect([27,30,31],'原俯视折堤删除，第三尊身后的雾水与石柱还显得均匀。','越过靴子看第三尊，挥锤后跟受力点，切去看镜头的表情和停姿。','复看片段间击打落点是否一致，水声留尾。')
inspect([32,34,35,37,36],'压短白影，去掉不合场的墙面。白衣、座铭与白像的次序可读。','举锤、见字、抬眼、辨认、放下。原声在白像与落锤镜头上。','看一次能否认出白像没被砸，并记住后四字。')
inspect([38,40],'删了像第一处的全台和重复正面大远景，石屑仍偏均匀。','乘叶接到近处发力，省略了上台动作。','暂留。若需接实，从脚落台面拍到挥锤。')
inspect([44,45,46,47],'第二片青叶反光和圆度仍稍像模型。已裁掉大白柱。','两步看鞋，落到褐叶的右手补回本剧破天锤。23 帧按手跟踪，仍省略登台。','复核微小握持、脚底受力和前后朝向，再决定是否整条补拍。')
inspect([48,49,50,51],'去掉成排的方块。16 帧碎石借自第四尊，局部翻转，可能看出重复。','听见碎响便低头，锤柄裂纹后看向最后一尊。','保留六次计数，若补拍需拍第五尊自有的落石，勿重复同一轨迹。')
inspect([53,54,55,56],'入台俯拍与后景略规整，最后一击的远景换成同场湖面。','眉眼与锤头同框，手里木柄先断，石像后倒。','观察短时间内是否能看清锤断，视线主要朝向石像。')
inspect([57,59,60,61],'阵心远处的铜叶和平台仍有沙盘感，近景沿用同台白光。','低头、空水面、回忆座铭、再抬眼。走下铜叶后切亮砖，再看脚踏下。','返程中段有省略，核对观众是否知道他看懂了提示。')
inspect([62,63,64,65],'白石柱和桥面很规整，远处水雾渐变偏均匀。','先观望亮柱，脚稳 10 帧就接起跑。跑步声音提前 4 帧。','桥形成是剧情动作，若补拍，保留水柱分层和湿砖的细纹。')
inspect([67,68,69,70],'桃林远桥保留浅景深，局部放大后偏虚。','先发现石头、俯身念字，听到动静才偏头望桥。','片尾声音来源留悬念，下一场要承接。')
assert all(('visual'in j)==('key'in j)for j in result)
write(u/'shot-review.json',dict(source=z['sha256'],priorSHA=cur['sha256'],referenceUse='preview-only',assessor='主剪辑自查，独立审稿另见 qc',previousIssues=oldStatus,previousBlockedByCurrentPolicy=history,orderedBy='134B',items=result))
print('old primary',oldStatus,'prior',len(beforeGroups),'new',len(R),'no blind reuse')
