from dockplan import *
loc=I/'rim/rescue';loc.mkdir(exist_ok=True,parents=True)
order=['ep1_s30_g1']
auth='用户第二集授权“按照你的发现修复吧，需要重新出片就出”“确认，出片，然后剪辑好整个第二集给我看”。本次明确纠正“不能说救人如救火，因为船家没有context，好歹也要说我婶婶病了，我要到仙灵岛求仙丹之类的”。只补船家第一次听到求助的这一组。'
def pre():
 k=order[0];rec=shot_take.shot_info(ep,k)[0]
 assert '救人如救火'in rec['text']
 text=rec['text'].split('渡口疾风')[0].replace('时长：17秒','时长：23秒')
 text+='''暴风雨将至，岸边栈桥，海面青灰，浪拍木桩，阴云无阳光。青年跑到一群正在收船的船家跟前，米衣青年在画左，白发灰须穿棕色的老船家、戴斗笠的年轻船工水生叔和帮忙拉绳的人都在右侧。青年刚跑完一程，胸口急促起伏，一边抱拳一边大声问众人。镜头侧前方看他脸，焦急恳切，一口气说完婶婶病危，再望向正忙着捆船的几个人，说清去哪里和要做什么，最后问谁肯送他，眼神在人群里寻找回应，绝不看镜头。众人先停手听，互相看看。青年等了一拍。风浪打上木桩，没人敢答应。白发渔翁仍攥着缆绳，转头望向青年，皱眉摇头说第二句。青年沮丧，忽然看到熟人，眼神转向戴斗笠的年轻人，急切喊水生叔。斗笠船工指向海浪，转回来对着青年说最后一句。青年愣住，没放弃，转头继续找人。实速，首句给足七秒，众人反应两秒，后半再轮流回答。普通话同期声，无音乐无字幕，不加旁白。每人只说标明归属的台词，音频只定各人声线。
李逍遥：各位船家，我婶婶病危，我得去仙灵岛求仙丹。谁肯送我一程？
渔翁：仙灵岛四面都是暗流。就是上了岸，也找不到通道。
李逍遥：水生叔！
水生叔：风浪这么大，你不要命了？'''
 assert text.count('各位船家')==1 and '时长：23秒'in text and '救人如救火'not in text
 goal=dict(rec,text=text,duration=23)
 src=I/'rim/harbour/assets.jpg';shutil.copy2(src,loc/'assets.jpg')
 save(loc/'proposal.json',{k:dict(old=rec,goal=goal,prompt=shot_pack.filled(text,rec['refs']),bound=sha(pack6(k)/'manifest.json'))})
 save(loc/'grant.json',dict(authorization=auth,before=sha(ep/'previews/ep02_crossing/preview.json')))
 save(loc/'models.json',invoke('GET /v1/models',dict(purpose='码头求船明确病因、目的地及所求之物'),lambda:MediaClient().request('GET','/v1/models',timeout=28)))
 viewer.directory=root/'.audit/adhoc_agents/2026-12-23/pier-context';viewer.directory.mkdir(exist_ok=True,parents=True);viewer.work=loc
 brief='你是本次唯一的独立观众，读所给拍摄稿，前一镜米衣青年从客栈一路跑过街巷抵达码头，下一镜张四犹豫要不要帮忙。船家从未听说主角的来意。检查大家如何听懂和回应，情绪、人物、动作有没有必改问题。只评所给图文，不用工具不派任务，不声称已听看成片。以通过或不通过开头，150字内。\n'+read(loc/'proposal.json')[k]['prompt']
 save(loc/'brief.json',dict(question=brief,source=sha(loc/'proposal.json')))
 viewer.ask('check',brief,[loc/'assets.jpg'])
if __name__=='__main__':pre()
