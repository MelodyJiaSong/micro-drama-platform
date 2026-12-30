from make3 import *
import viewer
aa=Path(__file__).resolve().parent/'angles';aa.mkdir(exist_ok=True)
scopekeys=['ep1_s2_g2','ep1_s3_g2','ep1_s5_g2']
grant='ep1，你通过剪辑的手段解决了一些问题，但是这可能让镜头远，近，特写的切换不符合正常的运镜，我们最在意的永远是quality，如果需要重出片子就重出，除非可以不牺牲质量通过剪辑解决问题在做，你再review一下，看看哪些可以剪辑解决，哪些要重出'
cloth='伙计的右肩头平铺一条薄米白棉布，松松搭在肩峰，前后两端沿胸背竖直垂下，敞口平直，不打结。背部、腋下和腰间没有行李。'
doorway='堂内望向晨光中的院子，青年在左，灰袍老道在右。老道从头到尾坐在门内青砖地上，背靠右门柱根，臀部贴地，一腿伸向左边门槛中段，一膝微屈，褐葫芦挂腰。头在站立青年腰带以下。'
rows=[
'''二楼长廊，沿廊看过去，左栏杆右客房。仅五个人。左边米色伙计，中央女掌柜，右侧敞开的客房门旁只有三位来客：黑衣头领、蓝巾随从、青衣随从各一人。
中广景连续拍摄，略侧机位，可看清房门、门槛和五人的相对位置。老板娘向画左的伙计凑近，两人侧脸对视，压低嗓子埋怨一句。他略欠身。她回身看客人，笑意一下出来，招呼三人，退开让路，掌心朝上将视线引向画右敞开的客房。镜头随她轻轻横移，留出空间看蓝巾和青衣转身跨进门内，头领仍在廊上等。她收手转回伙计，先看准他的眼睛，才叫他的名字。他迎上她的目光，点头听完。她说完备菜才往廊深处的楼梯走，画左伙计转向画右头领。用人物走位改变构图，不跳切。''',
doorway+'''
双人中远景从斜侧看清地面和门柱。伙计低头看着脚边的老道，偷瞥柜台一眼，怕挨骂，忙又低头摆手赶人。老道懒懒动了动鞋尖，抬眼看着他撒赖，青年白他一眼。留在同一画面让人看出一个想赶，一个偏不走。青年转身刚走一步，背后又传来央求，脚步就停了。顺他的回头，切到门内同轴线的中近景，右下方是坐着的老道的肩膀。他向左上方的青年比出一丁点。焦点落在青年低头看他的脸上，嘴上没答应，眼里先松了。停一拍。保持右侧门柱和院中石井位置。''',
doorway+'''
堂内连贯长镜头。中广景起，青年右手提一把月白釉梨形细颈单耳壶，环形壶口，无侧嘴，白盖合好。他走下左侧最后两级台阶。摄影机沿堂内跟行。右侧一声吸鼻子，他停脚转头，目光落向右下。镜头顺他视线缓移，露出右门柱根下的醉汉，酒壶还在左侧。老道闻香，眼睛跟着壶走，仰头哀求。青年犹豫，走到他跟前，护住壶，屈膝蹲到与他目光齐平。摄影机随蹲下自然降低，最后稳在两人侧面的双人中景，左边青年掌中那把白壶在两人之间，右边老道仍靠柱坐地。不切空门、手脚或壶的孤立特写。''']
def line(t):
 return [v.split('：',1)[1] for v in t.splitlines()if v.startswith(('李逍遥','李大娘','醉道士'))]
def plan():
 alljobs=jobs();audit={};sections=[]
 for k,r in zip(scopekeys,rows):
  j=alljobs[k];t0=j['text'];left=t0[:t0.index('主表演。') if '主表演。' in t0 else t0.index('光色基准：')]
  a=next(x for x in t0.splitlines()if x.startswith('光色基准：'))
  t=left.replace('米白店巾搭右肩。','')+a+'\n空间与连续性：'+cloth+'\n'+r+'\n声音：'+t0.split('声音：')[-1]
  v=dict(j,text=t)
  assert line(t)==line(t0) and not shot_pack.model_problems(v,'seedance2.5')
  p=live(k);m=read(p/'manifest.json')
  assert shot_pack.state(p,j)=='ok'
  assert not reference_use.inspect_pack(root,ep,p,m)
  answer=shot_pack.filled(t,j['refs'])
  audit[k]=dict(old=j,goal=v,proposed=answer,source=sha(p/'manifest.json'))
  sections.append(answer)
 save(aa/'proposal.json',audit)
 ask='你是此次补拍唯一独立冷观众。下面为第一集故事语境和补拍指示。检查机位与角色站位、换景别动机、动作在上下镜能否接住、对话是否合理。体会是否愿意看下去。只审给出的图文，不能宣称看过视频。只写结论“通过”或“不通过”，指出证据和必须修正的问题，250字以内。不要调用工具或派发任务。\n伙计从梦中被婶婶叫醒，拿了店巾到回廊。第一段后两位随从进房，领头留在走廊包店、给伙计赏钱。伙计把钱藏好下楼，婶婶叫他赶走门内倚右柱坐地的醉汉，醉汉说只讨酒。第二段后房客催菜，伙计把白壶和烧鸡端上楼，房客嫌酒淡，伙计提壶下楼。第三段之后青年已在左蹲着，给右边老道一口酒，老道一气喝光，答应三更教他剑法，最后才起身离开。\n'+'\n'.join(sections)
 if aa.name in ('continuity','porch'):ask=ask.replace('第一段后两位随从进房','之前两位随从进房').replace('第二段后房客催菜','本次第一段后房客催菜').replace('第三段之后青年','本次第二段之后青年')
 save(aa/'question.json',dict(text=ask,sha=sha(aa/'proposal.json'),grant=grant))
 if not (aa/'models.json').exists():save(aa/'models.json',invoke('models',dict(method='GET',route='/v1/models',purpose='第一集客栈三处原生景别补拍'),lambda:MediaClient().request('GET','/v1/models',timeout=24)))
 print([x['id'] for x in read(aa/'models.json')['models']if 'video' in x['id'] and x['available']],flush=True)
 viewer.directory=root/'.audit/adhoc_agents/2026-12-23/inn-coverage'/aa.name;viewer.directory.mkdir(exist_ok=True,parents=True);viewer.work=aa
 viewer.ask('blocking',ask,[aa/'assets.jpg'])
if __name__=='__main__':plan()
