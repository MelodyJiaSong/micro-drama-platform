from common110 import *
from tools.preview_handoff import check
from tools.service_request import RequestLog
from tools.media_client import MediaClient
from audience110 import review
from copy import deepcopy
d=read(src);print(check(d),flush=True)
assert d['sha256']==read(V/'played.json')['film']==read(V/'web.json')['sha']==sha(d['video'])
if not (W/'models.json').exists():
 save(W/'models.json',RequestLog(E).invoke('media_generation_service','models',dict(route='/v1/models',purpose='林战已有跃劈后加第二击及大妖消散余韵，仅补一个720p尾镜'),lambda:MediaClient().request('GET','/v1/models',timeout=32)))
g=d['seedance']['groups'][-1];assert g['id']=='G11'
p=W/'G12';(p/'upload').mkdir(exist_ok=True,parents=True)
assert not (p/'sent.json').exists()
files=[]
for z in g['inputs'][1:]:
 assert z['kind']=='image' and sha(z['path'])==z['sha256']
 x=deepcopy(z);dst=p/'upload'/Path(x['path']).name
 shutil.copyfile(z['path'],dst);x.update(path=rel(dst),source=z['path']);files.append(x)
lines=['接前一刀已经劈中的瞬间。中近景，画面右侧大叶妖被压弯却仍立着，卷须猛地绷紧，一条藤向画左抽回来。青年在画左，低弓步，双手的刀刃原本压在叶甲外层。他抽刀让开藤锋，肩膀一缩，重心落到后脚。藤尖擦过，叶甲被扯开，露出里面发着暗金微光的叶心。','顺着抽刀动作切同侧中全景，青年始终在左，重心前送，双手握紧同一把刀，蹬地拧腰，一记短促有力的横斩切中右侧大妖暴露的叶心，刀锋从它身前完整掠过，身体顺势收住。清楚看到刀刃接触叶心的那一瞬。这是本段唯一一次出刀。','刀刚切过叶心，一线金绿色亮光才沿叶脉急速绽开，大妖猛然一震，发出裂木般的低吼，卷须失力，庞大的叶甲从上到下轰然塌成一堆枯叶，砸得泥水溅起。','继续这个中全景，留足两秒不切。湿地上那堆枯叶散出细小的金绿光尘，带起几片叶子，余光映着水洼，逐渐熄灭。藤梢落定。青年在左喘息，刀尖缓缓放低，目光始终盯着右侧残叶。结束时地上仍有残叶，没有怪物再站起来。']
prefix='横屏古装真人武侠电影，真实外景镜头，自然速度。雨后冷雾与 @图片1 的湿泥林道，背景是笔直的树干和覆苔矮石。画左的赶路青年朝右，衣服看 @图片2，五官发式看 @图片3，高马尾，米色粗布短衫，黑护腕，神情紧绷，不笑。右手主握 @图片5 微弯单刃长刀，左手辅助，左腰空鞘，右后胯贴着 @图片6 的小灰布包。@图片4 的两只小叶妖已经倒在远处，留在画外。画右仅一只 @图片7 齐人高的深绿大叶妖，有卷曲的藤冠和层叠的阔叶甲。双方相距一刀长，沿同一动作轴拍，镜头不越轴。上一镜已经跃劈落地，这里直接从叶甲反弹接起。保留真实的重量、刀刃阻力和急促的临场反应，手腕脚步和肢体细节由你自然发挥。'
suffix='同期声清楚分层：湿藤破风，抽刃摩擦，横斩命中只有一次沉重裂响，紧接叶妖的低吼随倒地衰减。末尾两秒留碎叶落水、光尘清亮短促的消散声和一口喘息，声音自然收尽。全程无台词、喊话、音乐、旁白、字幕、画框、闪白或水印。'
times=[0,1.25,2.17,3.08,5]
shots=[dict(item=52+i,text=f'镜头 {52+i}（组内 {times[i]:.2f}–{times[i+1]:.2f} 秒）{txt}') for i,txt in enumerate(lines)]
m=dict(id='G12',title='藤蔓反扑、横斩和余光',seconds=5,prefix=prefix,shots=shots,suffix=suffix,inputs=files)
q=p/'prompt.txt';q.write_bytes(joined(m).encode())
m.update(promptPath=rel(q),promptSha256=sha(q));save(p/'manifest.json',m)
plan=W/'plan.json'
save(plan,dict(groups=[m],model='seedance2.5',resolution='720p',ratio='16:9',reviewHash=sha(src),review=rel(src),cut=d['sha256'],lead=d['items'][46:50],trim='G11止于第一击叶冠受压回弹，删除旧版倒地',items=shots))
save(W/'scope.json',dict(directives=['我要seedance出的真实片子','你就把战斗全部做完，然后把后面的preivew按照新标准更新完就行','拼了之后，我们改成两次攻击大怪物才死，然后死的时候加点特效声音驻留个1，2秒，好歹也是杀死一个小boss'],hash=sha(plan),episodeListen=sha(I/'listen.json'),groups=keys,range='林战收尾加第二次打击和声光余韵，已有跃劈保留至大妖倒下之前。战后故事板不变。',maxSubmissionsPerGroup=1))
question='独立观众审阅改拍计划。仅看提交的文字和附图，严禁工具或读写其他文件。图一是上一镜原始素材，取到2.0秒大妖仍站着为止，2.1秒之后的老结尾丢掉。图二是新尾镜七份资产。紧接喊完拼了的跃劈，观众应该清楚看见两次攻击大妖才败，并有约两秒特效声余韵。审视新尾镜能否承接旧片的站位、动作、声画和前因后果。明确通过或退回开头，1–5分且250字内说明。不要推断未拍画面已实现。\n'+joined(m)
review('cold',plan,question,[V/'G11.jpg',W/'refs.jpg'])
