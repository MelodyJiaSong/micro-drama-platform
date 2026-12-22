from route10 import *
before=read(out/'candidate_1/edit.json');current=read(out/'edit.json')
def shot(d,k):return next(j for j in d['items']if j['shot']==k)
third=read(pg/'ep03_arc_v3/audio_preview.json')
def seq(k):return [x for x in third['items']if x['chapter']==k]
def asset(q):
 return [dict(image=i['image'],sha256=sha(i['image']),role='review-only')for i in q['frames']]
cutaway=[dict(shot=x,frames=asset(items1[x]))for x in ('s21_st1','s21_st3','s21_st4')]
cutaway[-1]['frames']=cutaway[-1]['frames'][:2]
notes=dict(episode='EP02',scope='导演剪辑，不改变原分集、存档或第三集工作稿。',edl=sha(out/'edit.json'),order=[x['id']for x in current['chapters']],removed=sorted(set(q['shot']for q in prev['items'])-set(q['shot']for q in current['items'])),continuity=[
 dict(thread='赴约',setup=shot(current,'s13_st3')['t'],turn=shot(current,'s22_st1')['t'],meaning='同一个女孩两次唤李家哥哥，前一次是约定晚上见，后一次是急着叫他回家。'),
 dict(thread='红果',setup=shot(current,'s16_st5')['t'],turn='EP03 S32 st1、st6，S33 st2',meaning='保留买果和提走。登岛前从布袋里拿出红果，靠牙印辨认同一枚。'),
 dict(thread='买虾',setup=0,turn=shot(current,'s18_st1')['t'],meaning='鱼市没有虾，转向船家。张四也落了空。'),
 dict(thread='佩刀',status='仅保留提案，不修改第三集',proposed='建议放在第三集 S29 末与 S30 登船前之间，逍遥已决定登岛，收拾轻装。只用炉火、取刀、留钱、佩刀的短过场，无肉摊叫卖。检查与锤子、药包和果袋的同框关系，以及上船后左腰位置。',anchor=[seq('s29')[-1]['title'],seq('s30')[0]['title']],payoff='S32 st5 拔刀护身',source=cutaway),
 dict(thread='铁臂神鹰',status='S19 原段保留在上一版',proposed='等逍遥主动追问父母往事时再安排旧捕快出场。当前剪辑不以小屋突然开门切断问虾。')])
save(out/'continuity.json',notes)
print(notes['order'],notes['continuity'][3]['anchor'])

