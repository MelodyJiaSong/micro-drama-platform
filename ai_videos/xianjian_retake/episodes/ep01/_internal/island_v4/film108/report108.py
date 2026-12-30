from common108 import *
from mix108 import samples, integrated
from tools.shot_take import media_problem
from tools.preview_handoff import check
d=read(E/'previews/ep03_grove_native108/preview.json')
assert sha(W/'master.mp4')==d['sha256']==read(W/'played.json')['film']==read(W/'web.json')['sha']
assert len(read(W/'web.json')['inputs'])==77 and not read(W/'web.json')['errors']
assert not media_problem(d['video'],102)
print(check(d))
report=[
('穿雾见岛','水下升上海面，船家和少年反应分开，原声喊话明确。','外海到内湾水面突然变平。','用 14 帧叠化交代航程，保留两个人的视线。'),
('靠岸作别','踏上栈桥后先听船家叮嘱再回身答谢。','两人在这几句的音色有些接近，最后一句是背侧身。','留出回答和抱拳动作。仅调响度，未配新声。'),
('林下异响','湿地脚步、根爪和水滴的声音来自当次素材。','原先悬滴稍久。','缩短远景与悬滴，保留水洼起纹的因果。'),
('红眼','视线从树缝转回叶底。','原片已露出整只妖，削弱下一段悬念。','剪在红眼处，留到路上再展现全身。'),
('拔刀','叶尖逆飞，随后手摸向刀柄。','反打略长，原片含起势弦乐。','缩短空地镜头，原曲提前淡出。'),
('夹击','远处两只起扑分明，第一扑撞胸，下一扑横刀格挡。','末尾反向手位和下一镜接不严。','保留完整扑击和受力，删末尾反打，转向下一组。'),
('闪身','双妖远景清楚，身体闪开后回击。','两只同色，跨轴后个体不易辨识。','保留同框和完整闪身，缩短对峙，避开抬手跳变。'),
('击倒双妖','俯拍能看到从夹击到逐个击倒的关系。','动作快，树边一只倒地不显眼。','保留落点、收刀反应和下一镜地上两只的画面。'),
('守林者','大妖跳出后，少年张嘴说出“不是吧？”。','原片约 6.85 秒出现变小变色。','第 163 帧之前切走，保留蓄力，接风柱。'),
('避风反扑','先出现竖直风柱，避过后喘息，喊“拼了！”再伏身架刀。','风柱经过时会短暂挡住移动路线。现场口型比提示写的时间晚。','保留走出风柱的全景和开口近景，配乐随实际台词压低。'),
('迎扑还击','冲近、迎扑横刀、反击、倒稳都留在片中。','原片开头与前组末尾握刀角度有跳变。','从抢进动作接上，保留最后一刀和倒地余势。')]
credit=0
for k,(title,good,issue,fix),ed in zip(keys,report,read(W/'edit.json')):
 dir=W/k;r=read(dir/'receipt.json');z=read(dir/'video.json');p=dir/'original.mp4'
 assert sha(p)==z['sha']==ed['srcSha']==read(W/(k+'.scanned.json'))['video']
 assert r['submit_id']==z['sid']==ed['submit_id'] and rd(dir/'prompt.txt')==r['prompt']
 credit+=r['credit_count']
 text=f"""# {k}　{title}

救亲路上，少年想尽快过去。遇到拦路的妖怪时，先慌乱，再凭本能应对。

{good}

{issue}{fix}

原片抽帧见 [画面]({('../'+k+'.jpg')})。已核听原片及剪辑混音，未做自动转写。[独立画面意见](../take-eye.json)与[剪辑记录](../edit.json)对应本次素材。

本组取用区间 {ed['t']:.3f}–{ed['end']:.3f} 秒。供导演审看，尚未锁片。
"""
 (dir/'review.md').write_text(text,encoding='utf8')
save(W/'delivery.json',dict(at=now(),sha=d['sha256'],url=read(W/'web.json')['url'],credits=credit,sourceGroups=keys,decoded=True,asr='未做，已分段回听原片与混音',status='审看版，未锁片',loudness=integrated(samples(d['video'])),navigation='s31-s33-v108',browser=read(W/'played.json')['metrics'][1:]))
print(read(W/'delivery.json'))

