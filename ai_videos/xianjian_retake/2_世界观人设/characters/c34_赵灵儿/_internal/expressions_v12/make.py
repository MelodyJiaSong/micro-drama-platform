from pathlib import Path
import concurrent.futures as cf
import sys,subprocess,json,os,hashlib
work=Path(__file__).resolve().parent
c=work.parents[1];root=c.parents[4]
os.chdir(root)
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
base=c/'赵灵儿表情对照第七轮/ZL75.png'
assert sha(base)==sha(work.parent/'expressions_v11/ZL75.png')=='f47ff494268ef5164322aa254016bee211a455ec8097e9a0ed8a45c3dd47b873'
options={}
for i,(direction,degree) in enumerate([('左',90),('左',45),('左',20),('右',20),('右',45),('右',90)],1):
 if degree==90:
  name='正侧面'
  angle=f'严格九十度完全侧面。鼻尖在脸部轮廓的最{direction}方，背景衬出从额头、眉骨、鼻梁、鼻尖、嘴唇到下巴的清晰完整侧影，只能看见一只眼睛、一侧眉毛，远侧的眼睛被完全遮蔽。只见一个侧面，绝不回头看相机。'
 elif degree==45:
  name='四分之三侧面'
  angle='转约四十五度，明显的四分之三侧脸，露出两只眼，远侧的眼睛因透视显得更窄，鼻尖靠近远侧脸颊轮廓但仍在轮廓内。'
 else:
  name='轻转'
  angle='从正面轻轻转约二十度，双眼、两颊及两边唇角清楚，鼻尖偏离面部中心，有明确但轻微的左右透视差。'
 options[f'A{i:02}']=(f'向{direction} · {name}',f'镜头方位优先。人物的鼻尖和视线必须指向照片的画面{direction}边，向画面{direction}转头，肩膀随脸转过去，头部竖直、眼睛平视。'+angle+'保持与参考相同的自然闭唇浅笑，双唇松弛，不露牙，像正在安静听人说话。')
for i,(title,act) in enumerate([
 ('静静听','正对镜头，视线平齐，静静听人说话。眉心完全舒展，闭唇休息，双唇和面颊放松，没有用力笑，嘴角天生微翘，安详清澈而温暖。'),
 ('好奇','脸向画面右侧偏一点，头轻轻向肩膀歪，像刚看见落在蓝飘带边的一只萤火虫，往右上方看。眉梢抬起，杏眼睁亮，双唇自然微微张开，既惊讶又欣喜，不要出现虫子或其他道具。'),
 ('偷笑','下巴微微收起，脸接近正面，眼珠悄悄瞄向画面左侧，眉梢一挑，嘴角一边悄悄扬得高些，努力抿住笑，眼睛已经弯起来。俏皮机灵，像在藏一个小秘密。'),
 ('含羞','脸向画面左侧稍转，害羞地微微低头，目光垂向地面，长睫毛清楚，双颊微红，唇角带着藏不住的甜蜜笑意。是被夸奖时的小小得意。'),
 ('报名字','她刚转回脸对着镜头，眼睛亮起来，正在轻快地开口说自己的名字，嘴唇自然分开，露出一点上门牙，露出可爱自信的甜笑。声音仿佛刚从嘴边传出来，亲切大方。'),
 ('开怀','她被逗得忽然开怀大笑，脸微微朝画面右上方抬起，头轻轻歪向一边，双眼笑得弯弯，面颊抬起，嘴巴自然张开、露出整齐自然的上齿，笑意明媚、幸福有感染力。')
],1):options[f'E{i:02}']=(title,act)
def make(key):
 title,direction=options[key]
 f=work/f'ZL75_{key}.png';log=f.with_suffix('.log')
 if f.exists()or log.exists():return
 prompt=f"""请根据唯一附件，为这位中国古装仙侠剧的成年女演员拍摄同一场戏的另一张面部试镜照。必须是完全同一位二十岁出头的演员，身份、五官比例、脸型、服装、布光以附件中的赵灵儿 ZL75 为准。输出一张单人单幅的正方形1:1真人剧照。
本张务必实现以下头部方向和表演：{direction}
严格保持参考中的清秀纤细下颌和秀气的下巴，清亮灵动的杏眼、眉距、脸宽和面部骨相，尤其保留短而秀气的鼻梁、精巧微翘的鼻尖和柔和的花瓣形鼻翼，小弓形双唇，紧靠唇心的唇峰、中央一点唇珠、淡粉月牙下唇、自然轻翘的唇角。表情变化服从真实五官运动，面部明媚，有被爱包围的幸福感，细腻的皮肤肌理和发丝。
保持原图的中分长黑发、左右高双髻、两簇白珠花、浅蓝长飘带，宝蓝色暗花织锦无袖长比甲、白交领浅蓝细滚边和盘扣。背景仍是仙灵岛浅青绿色湖水与虚化竹影，清晨薄金色轮廓光，面部有明净柔和的补光。与原图相同的平视85毫米近景，从头顶发髻到上胸，双肩入画，双手在画外，脸居中、眼部清晰对焦。禁止拼图、文字、标志、水印。"""
 txt=f.with_suffix('.txt');txt.write_text(prompt,encoding='utf8')
 rel=lambda p:str(p.relative_to(root))
 cmd=[sys.executable,'tools/codex_image.py','--out',rel(f),'--prompt-file',rel(txt),'--ref',rel(base)]
 with log.open('x',encoding='utf8')as h:r=subprocess.run(cmd,stdout=h,stderr=subprocess.STDOUT)
 print(key,r.returncode,f.exists(),flush=True)
if __name__=='__main__':
 (work/'brief.json').write_text(json.dumps(options,ensure_ascii=False,indent=1),encoding='utf8')
 with cf.ThreadPoolExecutor(6)as pool:list(pool.map(make,['A01','A06','A02','A05','E01','E06','A03','A04','E02','E03','E04','E05']))
