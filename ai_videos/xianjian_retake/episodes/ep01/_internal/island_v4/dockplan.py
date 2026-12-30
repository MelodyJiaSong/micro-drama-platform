from send import *
from axisplan import viewer
from inkrefs import sheet
import copy
loc=I/'rim/harbour';loc.mkdir(exist_ok=True,parents=True)
auth='第二集修复沿用用户“按照你的发现修复吧，需要重新出片就出”“确认，出片，然后剪辑好整个第二集给我看”。本次指令“ep2 s30感觉还是明显少了镜头，少了交代，应该是李逍遥从客栈出来狂跑到码头然后开始让众人帮忙出海，这段要完整，不要偷工减料，要记住以后质量第一”。仅限调整后第二集出海之前，从客栈奔向渡口和求助。'
order=['ep1_s29_g1','ep1_s29_g2','ep1_s30_g1']
def refsbook():
 bank={}
 for k in ['ep1_s26_g1','ep1_s27_g2','ep1_s18_g3','ep1_s29_g1','ep1_s30_g1','ep1_s30_g2']:
  for r in shot_take.shot_info(ep,k)[0]['refs']:
   bank[r['key'].split('_')[0]+('v' if r['kind']=='audio'else '')]=r
 return bank
common='古装武侠真人实拍电影，真实动作和重力。灰米短衫青年始终高马尾浅发带，深色绑腿，同一灰麻包斜带过胸收在腰后，左腰系一把带鞘长刀，跑起来有重量。救亲心切，紧张喘气，眼下无红妆。沿轴线同侧跟拍，青年从左往右，人物只看去向或对话对象。定妆图只定脸和服色。'
end='保留自然同期声，脚步与水声随距离变化。无配乐、字幕、画面文字或水印。'
part=[
(11,'bg8 bg39 c1B c1 p30 p29','''客栈前院接余杭小巷，院里尚有一线斜阳，街面上云层正在遮住日光。一个连续跟拍，开场在院里对准客栈木门，米衣青年已经背好灰麻包，猛地从门槛内冲出来，几步跨过青石前坪，压住甩动的包带。摄影机顺势侧移跟出院门，平视侧后方能看见他的全身。他突然加快到全力奔跑，急切绕开墙根两只竹筐，沿青石窄巷向右冲刺，从前景一户晾衣杆后掠过。镜头稍微落后，让他跑到巷口。真跑，有蹬地和腾空，喘息越来越重。无对白。'''),
(12,'bg48 bg23 bgIdock3 c1B c1 p30 p29','''巷尾已能看见渡口。风雨将至，云层压低，青灰阴天，海浪拍桩，风把衣角向左吹。先侧面中景贴住米衣青年从左向右狂奔的上半身，喘气张口，鬓发贴住脸。两秒后切背面低机位，跟着他冲出巷口，眼前一下开阔，沿岸数条乌篷船被浪打得起伏，两三个船夫正合力往岸上拖绳。他沿坡道跑下最后四级矮石阶，奔向画右的木栈桥，迎上去，脚踏上木板，向正忙着收船的人群扬手招呼，刹住脚大口换气。看清一头是来路、另一头是栈桥和人群。有人发现他回头，无对白。'''),
(17,'bgIdock3 c31 c9 c1B c1 p30 p29 c31v c1v c9v','''渡口疾风，海面青灰，阴天压云，无阳光。刚跑到木栈桥的米衣青年在画左，面向画面右侧一群正在收船的船家。中广景，他大喘着气双手抱拳，朝三位船家大声求救说第一句。手持跟着他急切的目光转过去，船家手上的动作一停，年老的渔翁脸朝画左摇头说第二句，身旁的人也摆手护住缆绳，浪打船舷。他不死心地转向一旁戴大斗笠的青年船工，再往前一步叫他水生叔。斗笠船工回头直视他，指指拍上桩头的浪，急急拒绝。收在米衣青年愣住，听到旁边一声船绳拉紧的吱呀，转向画右更远处。白发渔翁和戴草笠的水生叔始终是两个人。每个人只说自己的一句，轮流完整说完，自然普通话，音频只定本人音色。
李逍遥：救人如救火！带我上仙灵岛吧！
渔翁：仙灵岛四面都是暗流。就是上了岸，也找不到通道。
李逍遥：水生叔！
水生叔：风浪这么大，你不要命了？''')]
def pre():
 if (loc/'models.json').exists():return
 refs=refsbook();choice={};images={};blocks=[]
 for k,(secs,assets,move)in zip(order,part):
  rec=shot_take.shot_info(ep,k)[0];r=[refs[x]for x in assets.split()]
  print(k,len(r),flush=True)
  text=k+'\n时长：'+str(secs)+'秒\n比例：16:9\n参考：'+'、'.join(chr(96)+x['key']+'=>@'+chr(96)for x in r)+'\n'+common+'\n调度：'+move+'\n'+end
  j=dict(rec,text=text,refs=r,duration=secs)
  assert not shot_pack.model_problems(j,'seedance2.5'),shot_pack.model_problems(j,'seedance2.5')
  assert shot_pack.state(pack6(k),rec)=='ok'
  for label,x in zip(assets.split(),r):
   f=root/x['path'];assert f.is_file()and sha(f)not in read(reg)['review']
   if x['kind']=='image':images[label]=f
  choice[k]=dict(old=rec,goal=j,prompt=shot_pack.filled(text,r),bound=sha(pack6(k)/'manifest.json'));blocks.append(choice[k]['prompt'])
 sheet(images,'dockassets',4,290,183)
 shutil.copy2(I/'first_light/dockassets.jpg',loc/'assets.jpg')
 save(loc/'proposal.json',choice)
 save(loc/'grant.json',dict(authorization=auth,old=sha(pp),live=sha(drama/'production_checklist.json'),before=sha(ep/'previews/ep02_crossing/preview.json')))
 save(loc/'models.json',invoke('GET /v1/models',dict(purpose='第二集码头前后补拍'),lambda:MediaClient().request('GET','/v1/models',timeout=28)))
def view():
 docs=read(loc/'proposal.json')
 viewer.directory=root/'.audit/adhoc_agents/2026-12-23/pier-dash';viewer.directory.mkdir(exist_ok=True,parents=True);viewer.work=loc
 brief='你是唯一独立冷观众，读给出的拍摄稿和图，不调用工具或派任务。不声称已看视频。前接客栈，主角刚服药、拿了包好的破阵工具，婶婶病危，得马上赶到仙灵岛求药。检查他从客栈一路奔向海边、到码头如何向大家求助、谁拒绝、之后为何转向张四，是否交代完整且有空间连续性。后接同一栈桥，没戴斗笠的张四在右边船头拉绳，问你想出海，主角再上前相求，张四念婶婶为人好，终于答应带他走。250字以内，结论开头明确通过或不通过。\n'+'\n'.join(x['prompt']for x in docs.values())
 save(loc/'brief.json',dict(question=brief,source=sha(loc/'proposal.json')))
 viewer.ask('check',brief,[loc/'assets.jpg'])
if __name__=='__main__':pre();view()
