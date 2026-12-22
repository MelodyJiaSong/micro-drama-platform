from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import sys,os,json,time,threading,subprocess
p=Path(__file__).resolve().parent
chars=p.parents[3];root=chars.parents[3];zl=chars/'c34_赵灵儿/_internal/recast_ZL10'
base=chars/'_internal/casting/G189/v8/ZL10.png'
guard=threading.Lock()
def imagejob(code,folder,text,refs):
 folder.mkdir(parents=True,exist_ok=True)
 target=folder/(code+'.png');log=folder/(code+'.log');prompt=folder/(code+'.txt')
 if target.exists() or log.exists():return
 assert all(f.is_file()for f in refs)
 prompt.write_text(text,encoding='utf8')
 cmd=[sys.executable,'tools/codex_image.py','--out',str(target.relative_to(root))]+[q for f in refs for q in ('--ref',str(f.relative_to(root)))]+['--prompt-file',str(prompt.relative_to(root))]
 with guard:time.sleep(1.6)
 with log.open('xb')as s:rc=subprocess.run(cmd,cwd=root,stdout=s,stderr=subprocess.STDOUT).returncode
 print(code,rc,target.exists(),flush=True)
female=['平静。正对镜头，眼睛认真地看着对方，眉心舒展，下颌放松，嘴唇轻合，无笑，给出客观的五官基准。','好奇。微向画右侧脸约二十度，眼神先过去，唇瓣轻启，眉梢微微扬起来，仿佛第一次听见远处有笛声。','喜悦。保持正面，眼睛一亮，认出熟悉的人，由衷地笑起来，露出少量上排牙齿，呈现少女的灵动。','警觉。头部向画左转约三十度，目光突然定住，像发现闯入者，双唇刚分开，疑问先于生气。','委屈。正脸带一点侧转，唇角收住，目光略向下看，内眉微抬，眼中只有一线水光。克制、没有落泪。','护人。下颌微收，眼神沉定，双唇自然合上，像温柔的人第一次下决心要护住一个朋友。坚定而不凶。']
male=['正脸平静。水平正视镜头，轻轻闭唇不带笑，英俊机敏。看清上睑与卧蚕的距离，真实男性眉眼。','心里有数。正脸看过来，眉毛一侧略提，嘴角有极浅的笑意，显得聪明有点调皮，双唇轻轻合拢。','开怀。正面，带点少年气的开朗微笑，只露一线白牙，眼神看着朋友，脸颊不挤眼睛。','听见动静。脸转向画面左边约35度，眼神骤然定住，眉心收紧一点，嘴唇微张，敏锐警觉。','惦念。脸朝画右转约二十度，目光略低，嘴唇轻轻闭合。刚听到父母的事，担心婶婶，不笑，不哭。','严格左侧面近景。鼻尖朝画面左侧，头部向左整整90度，只能看见一只眼睛。头部端正，肩膀跟随转向，平静，无笑，呈现鼻骨、额头、下颌和耳部轮廓。']
def female_job(i):
 text='''将附件中这同一位二十出头的成年演员拍一张真人电影极自然的表演近照，4:5竖幅，从完整发髻到胸口，平视镜头，日光柔和干净，背后是虚化的湖面和白莲。必须是图中本人，保留她独特的眼型、鼻唇、脸型和神采，左右双髻、白色珠花、淡蓝飘带、白交领和长款蓝暗花外衣。天真温柔、灵动端正。真实细腻的肤质，不施浓妆，下眼睑保持自然肤色。只改变这一瞬间的表情和头部角度。画面只有一个人，没有手、道具、文字、水印和边框。''' +female[i]
 imagejob('ZL10_'+str(i),zl/'expressions',text,[base])
def male_job(t):
 letter,i=t;ref=p/('X48'+letter+'.png');d=p/letter
 style={'A':'保持本版的自然杏眼，眼裂清晰，目光舒展安静。','B':'本版上眼睑再打开一点，眉尾略挑，神情聪明敏锐。','C':'本版眼睛更加饱满，外眼角舒展，真挚明亮，阳光亲切。'}[letter]
 if i==6:
  text='''制作一张独立的横向宽画幅真人全身三视图，横宽竖高约 1.9:1。图一是本次选角，五官完全以图一为准，头发、发带、肩腰、眼神不变。图二只作为服装、对齐与排版依据，人物容貌改成图一。只出现同一位成年男演员三个等大完整身体，按顺序从左到右为正面自然站立、严格左侧面站立、背面站立。每个人从发髻到布靴均完整入画，脚底在同一水平线，头顶边距相同。高挑，宽肩窄腰，游泳运动员般匀称。黑马尾与米白发带，米色粗麻毛边短袖交领衫、窄赭棕里领、象牙白长袖、黑色缠腕、宽黑色护腹与黑布腰封、垂带结头在他自己右前腰，米白粗麻衣摆垂至膝上，黑色束脚裤、绑腿与黑短靴。双手空，脸部不涂腮红和眼影，眼下自然肤色。正面看向观众，放松，微微含笑不露齿，眼睛张开，不眯眼。素暖灰色无缝棚背景，真实摄影，均匀日光，脚下接地阴影，不要道具，不要字和框线。'''+style
  imagejob(letter+'_6',d,text,[ref,chars/'c1_李逍遥/views/c1_李逍遥_views.png'])
 else:
  text='''真人古装电影试妆，拍附件中的同一位二十二岁男演员。脸部骨相、眉形、鼻唇、清朗的眼神、黑发和米白布带高马尾，米色粗麻交领短衫、身材比例均与参考一致。4:5竖向单人近景，从完整头顶发髻至胸部，头顶稍留空气，平视85毫米，眼睛对焦，柔和中性日光，浅灰低对比影棚背景。真实自然皮肤、深色虹膜、上眼睑自然睁开，眼神有焦点，眼睛有一小点窗光。下睑、卧蚕和颧骨全是干净的自然肤色，去掉发红、红眼妆和红色眼袋。不要刻意瞪大，不要眯眼，不要咧嘴憨笑，不要磨皮。单人单图，无手、无字、无道具。'''+style+male[i]
  imagejob(letter+'_'+str(i),d,text,[ref])
if __name__=='__main__':
 with ThreadPoolExecutor(8)as pool:
  jobs=[pool.submit(female_job,i)for i in range(6)]
  for i in [6,0,5,1,2,3,4]:
   for l in 'ABC':
    for tick in range(160):
     if (p/f'X48{l}.png').exists():break
     time.sleep(2)
    if (p/f'X48{l}.png').exists():jobs.append(pool.submit(male_job,(l,i)))
  for x in jobs:x.result()

