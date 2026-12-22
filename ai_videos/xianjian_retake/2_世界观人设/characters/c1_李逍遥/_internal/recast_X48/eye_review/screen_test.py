from pathlib import Path
import subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
p=Path(__file__).resolve().parent
chars=p.parents[3];root=chars.parents[3]
base=chars/'_internal/casting/G001/v6/X48.png'
assert base.exists() and (root/'tools/codex_image.py').exists()
common='''编辑附件中这位二十二岁古装男演员的选角照，保持他本人，保留完全相同的年轻阳光的五官身份、眉毛、直鼻梁、下颌线和浅酒窝，黑发高马尾和米白布带、穿着米色粗麻短褂、白袖、黑护腕、黑腰封，游泳运动员般宽肩身形。4:5真人电影竖幅，同样的日光庭院人像、取景范围、头部角度。只对眼周和笑的程度做非常精细自然的微调。清除下睑外缘和眼下至颧骨处的红妆、红晕与发红，让卧蚕到下眼眶恢复与面颊相近的干净中性自然肤色，保留真实细纹和立体阴影。使目光聪明、敏锐，虹膜轮廓和眼白清楚，成年男性英挺俊朗，不呆、不瞪眼、无美瞳、没有眼线、没有美颜磨皮。注意双眼要比原参考里笑眯眯的样子睁开一些，清亮的眼神里要有思考，别傻笑或满口露牙。只有一位演员，无字无水印无对比框。'''
variations=['自然放松的正脸中性定妆。微微抬起上眼睑，眼裂高度比原来大约增加一成半，放松卧蚕和脸颊，嘴唇自然闭合，眉心松弛，平静含蓄的好奇眼神，像刚听见声音。','眼睛自然睁开，眼中映有真实窗光，眼裂高度增加约两成，依然俊朗修长。保持逍遥灵动机敏的气质，像是猜到了一个答案，只微微挑起一侧眉梢，唇角稍弯，闭嘴藏笑，不要歪嘴。','成年俊朗的男子，眼睛明亮，真诚又有神，眼裂高度增加两成。鼻翼和面颊自然放松，保留阳光自信的浅笑，嘴唇刚张开只露一线白牙，下睑不挤起，不咧嘴，刚要开个玩笑的灵巧表情。']
def go(i):
 time.sleep(i*2)
 key='X48'+chr(65+i)
 f=p/(key+'.txt');log=p/(key+'.log')
 if log.exists():return
 f.write_text(common+variations[i],encoding='utf8')
 with log.open('xb')as stream:
  r=subprocess.run([sys.executable,'tools/codex_image.py','--out',str((p/(key+'.png')).relative_to(root)),'--ref',str(base.relative_to(root)),'--prompt-file',str(f.relative_to(root))],cwd=root,stdout=stream,stderr=subprocess.STDOUT)
 print(key,r.returncode,flush=True)
with ThreadPoolExecutor(3)as pool:list(pool.map(go,range(3)))

