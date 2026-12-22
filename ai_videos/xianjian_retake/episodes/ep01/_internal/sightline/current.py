from make3 import *
import check3,runpy
oldq=q
l=Path(__file__).resolve().parent
auth='你自己review一下，然后把发现的问题，能genralized的加入test case里面，然后自我修复，允许你重新出片一次改进问题。剪辑好了给我成片url'
keys2=[key(u) for u in ('s2g2','s2g4')]
def park4(f):
 p=l/'before'/f.relative_to(drama)
 if not p.exists():p.parent.mkdir(exist_ok=True,parents=True);shutil.copy2(f,p)
 return p
backup=park4
cue='要求先转向伙计再开口。老板娘在说“逍遥”前，从客人转向伙计。'
turn='同一句话，视线不变，听者与镜头分开。双人镜头，领头看着伙计。切近景，领头看着伙计。'
scene=[
'''空间与连续性：二楼木廊，伙计始终在画左栏杆旁，老板娘站中间，来客与敞开的房门都在画右。伙计右肩搭米白店巾，脸按近照，衣服按全身照。镜头在两人侧面，观众清楚看见彼此的眼睛。
表演：老板娘先侧身朝左，抬眼与年轻伙计对视，低声埋怨，伙计赶忙看回她。再转向右边来客，换上笑脸。“里边请”时手掌和目光一起送到右边门框，蓝巾和青衣开始往屋里走。
'''+door+'\n'+cue+'''
她先收手，转回画左，视线落稳在青年眼睛上，两人同框侧面对望，说完“替我招呼着”，青年看着她点头。“我去备酒菜”才动身走向梯口。黑衣客仍在门外等。''',
'''空间与连续性：二楼廊上，木门敞开。伙计在画左面向右，店巾在右肩，脸按近照。黑衣领头在画右面向左，手已伸入怀中。沿用两人侧面的机位，镜头站在两人连线之外。
表演：领头从怀中取出钱袋，眼睛盯着画左青年双眼，压低嗓音下令。保持侧脸，画面左缘留着青年的侧脸与肩作对手。
'''+turn+'''
“拿着”时他把钱袋放入伙计摊开的双掌，放稳撤手，继续看着对方讲完条件。伙计先接住，抬眼望向画右的客人，捧着钱袋躬身道谢。客人转身进屋，从里面合严木门，门闩一响。从此门一直关着。伙计侧耳确认无人，解开袋口，拇指拨开并排扎好的短钱串，认出是店里常收的百文一束，扫过五束的绳结，手心掂掂分量，惊喜地估了个数。把整只袋子连绳都塞进交叠的衣襟，抚平衣料，空手转身。
'''+bag]
def prepare():
 for f in [pp,bp,reg,nav,cc,drama/'production_checklist.json',drama/'production_checklist.md',src2/'audio_preview.json',src01/'audio_preview.json']:
  if f.exists():backup(f)
 current=read(pp)
 for idx,k in enumerate(keys2):
  j=next(x for x in current['content']['scenes'][1]['groups']if x['id']==k)
  u=next(x for x in read(backup(pp))['content']['scenes'][1]['groups']if x['id']==k)
  z=u['text'];z=z[:z.index('空间与连续性：')]+scene[idx]+'\n声音：'+z.split('声音：',1)[1]
  j['text']=z.replace('怎么才来呀','怎么才来啊').replace('偷看钱袋后','掂过钱串后，惊喜地估价，首句尾音上扬').replace('表情、眼神、呼吸跟随处境','目光落在对手眼睛上，镜头只是旁观者').replace('脚步忙，语速明快','先站定说话，明快')
  assert not shot_pack.model_problems(j,'seedance2.5')
  assert j['refs']==u['refs']
 save(pp,current)
 if not(l/'models.json').exists():save(l/'models.json',invoke('models',dict(method='GET',route='/v1/models',purpose='EP01 第二场对话朝向一轮补拍'),lambda:MediaClient().request('GET','/v1/models',timeout=24)))
def tag(n):return 's2_sightline_cold_b'
def review(n):
 return '你是唯一的独立冷观众。只看以下第二场连续拍摄稿及附图。前情是客栈伙计从卧房出来，结尾他要去赶走门口的醉汉。第二组和第四组补拍，其他组沿用。检查两组与相邻镜头衔接、人物目光和手势、说话对象、时序、赏钱去向和动机，是否能读懂且愿意看下去。不要调用工具，不把成片当成已经看过。250字内答通过或不通过，指出必改项及动作证据。\n'+'\n'.join((live(k)/'prompt.txt').read_text('utf8')for k in jobs() if k.startswith('ep1_s2_'))
def test():
 check3.q=l;check3.validate()
 a=read(l/'flow.json');run=check3.run
 for name in ['address-cue','face-across-cut','look-target']:
  fn=run(name)['check'];r=[fn(check3.cases/name/i)for i in ['before','after']];assert r==[False,True];a['replay'][name]=r
 for k,name,row,old1,new1 in [(keys2[0],'address-cue',cue,'”前','”后'),(keys2[1],'look-target',turn,'切近景，领头看着伙计','切近景，领头看着镜头')]:
  actual=next(x for x in (live(k)/'prompt.txt').read_text('utf8').splitlines()if x==row)
  fn=run(name)['inspect_text'];assert fn(actual)and not fn(actual.replace(old1,new1))
  a['real_prompt'].append(actual)
 a.update(eye_mutation='颠倒开口顺序、切近景改看镜头都拦截。图片题为定点标注的侧转回归，真实表演另看。')
 save(l/'flow.json',a);print('PASS',len(a['replay']),flush=True)
 check3.auth=auth;check3.review=review;check3.tag=tag;check3.audit(2)
if __name__=='__main__':(prepare if 'prep'in sys.argv else test)()
