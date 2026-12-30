import json
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from tools.service_request import RequestLog
from tools.codex_image import generate
TOPIC=ROOT/'ai_videos/edu_videos/tansuo/t01_inside_a_chip'
CAST=TOPIC.parent/'_shared/cast'
name=sys.argv[1]
assert name in {'desk_start','desk_return'}
version='v3b'
out=TOPIC/f'storyboard/frames/{name}_{version}.png'
refs=[CAST/'lin/turnaround.png',CAST/'kai/turnaround.png',TOPIC/'storyboard/P01.png']
base='''一张电影写实科普探索故事板首帧，横幅16:9。参考图1只用于林的脸、低发髻和服装：灰色外套，琥珀黄袖口条，白色内搭，唯一黑色圆表戴在左手腕。参考图2只用于凯的脸、卷发和服装：深蓝连帽衫、米色斜肩带。参考图3只用于同一暖光书桌、窗光、书架、写实质感和人物关系，不照抄它的动作。只画两位固定成年主角林和凯，不画多视图。桌面主体是一件独立展示用的无品牌黑色方形芯片封装（约指甲大小、平整不透明黑壳，不是透明裸硅片），放在一个浅灰色小托盘里，旁边一把镊子。背景桌面干净，不画拆开的手机，不画屏幕、文字、数字或发光电路。表现在不发光，不做科普示意图。自然肤质、自然眼神、自然手指，像真实两人熟悉地交谈，克制而有好奇心。'''
actions={
'desk_start':'中近景，凯坐在左边，右手用镊子轻轻夹着黑色封装样品，悬在托盘上方，凑近仔细观察；林坐在右边，视线看凯手中的样品，准备问他想看什么。林双手自然放在桌边，表留在左腕。两人都尚未开口，动作开始前的瞬间。样品、托盘和镊子的关系一眼可见。',
'desk_return':'中近景稍偏凯的侧面，凯在左，林在右。两人已回到同一暖光桌前，黑色封装样品平放在浅灰色托盘里，镊子放在托盘外。凯低头认真看着样品，一只手的食指悬在样品旁边而不碰它，神情是刚有了新理解后的安静惊讶；林看着他的反应，轻微微笑。不开手机，不摆教学手势，不扬起表。动作是下一句制造疑问开始前的瞬间。'}
prompt=base+'\n'+actions[name]
if name == 'desk_start':
    refs.append(TOPIC/'storyboard/frames/desk_start_v3_rejected_pins.png')
    prompt += '''\n第4张参考图是本镜头需要局部修正的原图。严格保持第4张图的两人容貌、位置、手部动作、镊子、浅灰托盘、暖光书桌和林左腕唯一圆表；仅修正镊子夹住的芯片封装。该样品必须是BGA底面焊球封装：平整不透明的黑色小正方体，四个侧边完全平滑、连续、无任何向外伸出的金属引脚或齿状物。所有电连接只在封装底面，本镜头底面背向镜头因此连接不可见。镊子夹住光滑侧边，顶部是干净完整的黑色方形平面；保持原图同等指甲大小。不是四边带脚的QFP封装。'''
if name == 'desk_return':
    refs.append(TOPIC/'storyboard/frames/desk_return_v3.png')
    prompt += '''\n第4张参考图是本镜头需要局部修正的原图。严格保持第4张图的两人容貌、位置、手部动作、表情、镊子、浅灰托盘、暖光书桌和林左腕唯一圆表；仅修正托盘里的芯片封装。该样品必须是BGA底面焊球封装：平整不透明的黑色小方块，四个侧边完全平滑、连续、无任何向外伸出的金属引脚或齿状物。所有电连接只在封装底面，本镜头底面朝下放在托盘里，因此连接全部隐藏不可见。顶部是干净完整的黑色方形平面；保持原图同等指甲大小与位置。不是四边带脚的QFP封装。'''
out.parent.mkdir(parents=True,exist_ok=True)
(out.with_suffix('.prompt.txt')).write_text(prompt,encoding='utf-8')
result=RequestLog(TOPIC).invoke('codex_imagegen','image_gen',{'prompt':prompt,'refs':refs,'out':out,'authorization':'用户要求需要时直接重生成故事板图片，follow-up077'},lambda:generate(out,prompt,refs,timeout=900))
(out.with_suffix('.receipt.json')).write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print(out,flush=True)
