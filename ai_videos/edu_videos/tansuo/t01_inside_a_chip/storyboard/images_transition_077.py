import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.service_request import RequestLog
from tools.codex_image import generate

TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t01_inside_a_chip'
CAST = TOPIC.parent / '_shared/cast'
name = sys.argv[1]
assert name in {'watch_depart', 'shrink_tray'}
out = TOPIC / f'storyboard/frames/{name}_v3.png'
assert not out.exists(), '已有产物，禁止重复提交'
refs = [CAST / 'lin/turnaround.png', CAST / 'kai/turnaround.png', TOPIC / 'storyboard/frames/desk_start_v3b.png']
base = '''电影写实科普探索故事板首帧，横幅16:9。只画两位固定虚构成年主角，不画多视图。参考图1用于林的容貌、低发髻、灰外套、琥珀袖口条和白内搭，唯一圆形黑表固定在她左手腕。参考图2用于凯的容貌、深棕卷发、深蓝连帽衫和米色斜肩带。参考图3是必须延续的暖光书房：同一窗格、书架、木书桌、浅灰矩形小托盘、同一把金属镊子、同一黑色方形BGA封装样品。不是实验室或维修工作间。样品四个侧边完全光滑连续、没有向外伸出的引脚或齿；底面连接被遮住不可见，顶部完整不透明哑黑，真实大小约指甲大小。样品一直在灰托盘内部，绝不能放到裸木桌上。镊子留在托盘外右侧的木桌上。不出现手机、主板、屏幕、可读文字、数字、界面或追踪信号线。人物自然写实，保持脸和衣服一致。'''
actions = {
    'watch_depart': '''与参考图3同尺度的中近景，凯在左、林在右，仍正常人类大小坐在桌边。凯刚把黑色封装样品放平在浅灰托盘中央，镊子已经平放托盘外右边，凯右手刚从托盘旁收回，视线转向林的手腕。林稍举左前臂，右手食指准备按左腕的圆表，表面只有一点克制的琥珀微光，没有数字。两人身体和手臂完整自然，托盘内样品清楚可见。是启动神奇缩小的前一刻，不讲解工具，不出现说明字，不做夸张教学姿势。''',
    'shrink_tray': '''神奇缩小已经发生，只有一对微小的林与凯，两人全身站在浅灰托盘内部的平底上，位于同一黑色BGA样品左侧，一起望向样品准备走近。低角度微距镜头从托盘内拍摄，托盘灰色底面与边沿清楚表明地点。黑色平顶光滑方块样品占画面右侧，侧壁约两位微型人物的腰高，正方形顶面的宽度约人物身高六倍；不是高楼、不是城市。两人鞋底实实在在落在灰托盘底面，不站在木桌上，也不站在芯片顶面；全景可辨两人服装轮廓，林左腕圆表一点淡琥珀余辉。背景越过托盘边沿可见同一温暖木书桌、右侧远处同一把巨大镊子，书架窗光虚化。没有正常尺寸的第三个人，没有重复人物或悬浮人物。少量暖色微尘和柔和光晕表现神奇缩小氛围，不画电流信号、不追光线、不出现新设备。'''
}
prompt = base + '\n' + actions[name]
out.with_suffix('.prompt.txt').write_text(prompt, encoding='utf-8')
result = RequestLog(TOPIC).invoke('codex_imagegen', 'image_gen', {'prompt': prompt, 'refs': refs, 'out': out, 'authorization': '用户授权必要重图；follow-up077，补齐启表与托盘缩小连续性'}, lambda: generate(out, prompt, refs, timeout=900))
out.with_suffix('.receipt.json').write_text(json.dumps(result, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
print(out, flush=True)
