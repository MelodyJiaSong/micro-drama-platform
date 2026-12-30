from inventory import *
import re,math
from tools.seedance_schema import Prompt,Uploads,render,require_compiled,VERSION,PURPOSE,KINDS
def clean(t):return re.sub(r'\s+',' ',str(t)).strip().replace('@','')
def lines(r):
 s=r['speakers'];t=r['subtitle'].strip()
 if not s:return []
 if not t and r['key']=='s34_st35':return [('李逍遥','婶婶，等我回来。')]
 if len(s)==1:return [(s[0],clean(' '.join(x.split('：',1)[-1] for x in t.split('　'))))]
 if '：' in t:
  if r['key'] in ('s62_st1','s66_st1','s99_st1','s101_st1','s102_st2','s106_st1','s118_st1'):
   order={'s62_st1':[1,0],'s102_st2':[1,0,1],'s118_st1':[1,0,1]}.get(r['key'],[0,1])
   return [(s[i],clean(x.split('：',1)[1])) for i,x in zip(order,t.split('　'),strict=True)]
  t=t.replace('老伯：','小玉父亲：').replace('小孩：','买菜小童：').replace('小姑娘：','求药姑娘：')
  known='|'.join(map(re.escape,s));bits=re.split('('+known+')：',t)
  assert not bits[0].strip(),(s,t)
  return [(who,clean(txt)) for who,txt in zip(bits[1::2],bits[2::2])]
 return list(zip(s if r['key']=='s43_st10' else s[::-1],t.split(maxsplit=1),strict=True))
transitions={
 's1_st5':{'李逍遥':'他从床沿滑到地上，手肘回搭床边，重心由床面转到地面。'},
 's1_st8':{'李逍遥':'承接上一镜扶床起身的动作，他已经站稳，两脚踩实地面。'},
 's50_st5':{'李大娘':'从服药后到入夜，李大娘已经自行下床，站到逍遥身边。','李逍遥':'头晕后他沿桌边滑坐在地，入夜才醒转。'},
 's50_st6':{'李逍遥':'听见婶婶的声音，他撑地起身，重心回到双脚。'}}
def describe(r,t):
 zone=r['place'];st=r['key'];people=r['actors'];part=r['part']
 title=r['title'];action=clean(r['detail']) or title
 record=filming.get(tuple(st.split('_')),{}) if part in ('ep01','ep02','ep03') and not (st.startswith('s31_') and part=='ep03') else {}
 def hit(pat):return bool(re.search(pat,action+title))
 spoken=lines(r)
 off=r.get('off',[])
 length=sum(len(s) for _,s in spoken)
 seconds=max(4,math.ceil(t['end']-t['t']-.0001),math.ceil(length/4.8+.6))
 ms=seconds*1000
 mood=('嗓音放轻，尾音略停，气息不稳' if hit('哭|泪|死|伤心|家书|哽咽') else '咬字急促，重音落在动词上' if hit('急|喊|大叫|吼|斥|怒|抢|快跑') else '轻快带笑，句尾收住气息' if hit('笑|逗|乐|高兴') else '压低音量，字头清晰，保留换气' if hit('低声|小声|悄|耳边') else '自然交谈，按语义换气')
 dialog=[];cursor=250
 for i,(name,words) in enumerate(spoken):
  end=cursor+round((ms-500-120*(len(spoken)-1))*len(words)/length)
  voice=name in off
  intent='内心独白，贴耳轻声' if '心声' in words else '记忆中的话音，声音略远' if '回忆' in words or '回想' in r['subtitle'] else mood
  words=words.replace('（回忆）','').replace('（心声）','')
  dialog.append(dict(startMs=cursor,endMs=end,speaker=name,words=words,voiceOver=voice,delivery=intent+('，疑问处微抬尾音' if '？' in words else '')))
  cursor=end+120
 poses=[];cast=[];contacts={}
 for a in people:
  name=a['name'];p=packs[a['pid']];target=a['target']
  pose={'lying':'卧靠','standing':'立定','seated':'坐稳'}[a['pose']]
  if name.startswith('绿叶'):pose='贴近叶丛'
  if st in ['s1_st2','s1_st3','s1_st4'] and name=='李逍遥':pose='床上侧卧'
  sight=('视线落向'+target if target else '视线沿画面'+a['face']+'延伸')
  poses.append(f"{name}（{a['mark']}）距画左{round(a['feet'][0]/12.8)}%，离机位{r['dist']+a['y']:.2f}米，{pose}朝{a['face']}，{sight}")
  contacts[name]='床面承重' if pose in ('卧靠','床上侧卧') else '近地叶层' if name.startswith('绿叶') else '按位置图的支撑面承重'
  if pose=='坐稳' and name=='李逍遥' and st.startswith(('s1_','s50_')):contacts[name]='床边地面坐姿'
  appearance={'李逍遥':'身形修长，束发与鬓角碎发按原照，保留少年眉眼的英气和笑时的神采。','赵灵儿':'清秀柔和的眉眼，发辫与发饰按定妆，脸颊轮廓自然，绝不放大头部或眼睛。','姥姥':'面部保留年长者的纹理，发髻轮廓清楚，肩背端正。'}.get(name,'')
  perf=sight+'。'+(mood+'，说完先收唇再换气。' if name in r['speakers'] and name not in off else '以叶片伸缩体现警觉，不长出人脸。' if name.startswith('绿叶') else '不开口，随动作改变视线和呼吸。')
  cast.append(dict(name=name,marker=a['mark'],appearance=appearance+f"{p['stage']}，{p['costume']}。按整卡锁定脸型、轮廓、衣料层次及比例。",performance=perf))
 anchors='、'.join(r['anchors']);props='、'.join(r['props'])
 stage='；'.join(poses) if poses else '镜内无人，以'+title+'为视觉重心，固定物的前后关系不变'
 stage+='。'+''.join(transitions.get(st,{}).values())+'以'+anchors+'校正左右和纵深。'
 light=clean(record.get('lighting','')) or ('保持夜色，暗部保留冷色层次，灯火只照亮邻近表面，远景不补亮。' if re.search('夜|更天|灯笼|烛',zone+title+action) else '沿用'+zone+'空景的主光方向，亮面不过曝，遮挡处自然渐暗，移动投影随物体同步。')
 light+='保持光源方位与投影连续。'
 if re.search('海|水边|船|河|码头|池|湖',zone):sound='远处水声连续，近处水花随运动起落。'
 elif re.search('街|镇|集市|码头',zone):sound='街巷的远脚步与风声，不出现可辨认的额外对白。'
 elif re.search('山|树|林|岛|崖|野',zone):sound='风声保持距离层次，近处动静跟随受力点。'
 else:sound='保留空间的低声底噪，近处动作声短促，余响自然衰减。'
 camera=f"镜心高{r['eye']}米，等效{r['lens']:.1f}毫米，起始焦平面距机位{r['dist']}米。"
 camera+=clean(record.get('camera','')) or ('近景留足视线方向的空间，焦点跟随眼睛，不突变焦距。' if r['close'] else '固定轴线，以'+title+'为焦点，动作不越出画框，不跳轴。')
 if record.get('action') and len(record['action'])>len(action) and set(record.get('cast',[]))=={a['pid'].split('_')[0] for a in people}:action=clean(record['action'])
 if not spoken and r['subtitle']:action+=' 叙事依据为“'+clean(r['subtitle'])+'”，不叠字、不朗读。'
 parts=[s for s in re.split('(?<=[。！？])',action) if s.strip()]
 start='、'.join(a['name'] for a in people) if people else title
 first=parts[0].strip()
 main=''.join(parts[1:]).strip()
 motion='重心先转，衣摆和发梢稍后跟上' if people else '保持环境方位，只有景内细节变化'
 if hit('剑|劈|砍|扑|撞|跑|挡|跳|飞'):motion='发力前短暂蓄势，动作沿来势展开，末端留出惯性'
 if hit('看|望|回头|目光|盯'):motion='视线先落点，头部随后跟进，肩线最后稳定'
 if not main:main=first;first='先交代'+start+'与'+anchors+'的相对位置，保留动作开始前的一瞬。'
 split=int(ms*(.42 if first in action else .16));tail=ms-350
 beats=[dict(startMs=0,endMs=split,movement=stage.split('。')[0],action=first+'按起始空间关系展开。'),dict(startMs=split,endMs=tail,movement=motion,action=main+'维持画面内的遮挡顺序。'),dict(startMs=tail,endMs=ms,movement='保持本镜末段的运动方向',action='让“'+title+'”的余势落稳，保留下一镜衔接所需的视线与物件状态。')]
 body=dict(key=st,positionReference='@图片3',actors=cast,scene=zone+'。固定空间参照为'+anchors+'。'+('道具保持原有形制与数量：'+props+'。' if props else '保留前后景的真实距离。'),frameZero=zone+'内，'+start+'入画。'+stage,positions=stage,beats=beats,camera=camera,light=light,sound=sound,dialogue=dialog,endFrame='停留在“'+title+'”完成后的自然状态，画面不淡出，不切换机位。')
 spec=Prompt(id=part+'_'+st,mode='scene' if people else 'insert',seconds=seconds,ratio='16:9',shots=[body],style='真人古装仙侠实拍质感，自然皮肤纹理，布料、木石和水面有真实光影与重量。',negatives='分身 双胞胎 额外路人 错脸 换装 夸张头身比 错口型 畸形关节 多指 穿模 物体瞬移 现代器物 游戏引擎渲染感 塑料材质 动画感 几何人偶 参考图标记 箭头 拼贴边框 字幕 水印 配乐'.split(),requirements='一个连续镜头，无剪切。动作有预备、重心转移和惯性，禁止模仿几何图的僵硬姿势。')
 return spec,contacts
if __name__=='__main__':
 for k in read(w/'design.json'):
  for r,t in zip(read(w/'layouts'/k/'projection.json'),read(w/'sync'/k/'timeline.json')):
   try:describe(r,t)
   except Exception as e:print(k,r['id'],str(e)[:90])


