import sys,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[5]
sys.path.insert(0,str(ROOT))
from tools.service_request import RequestLog
from tools.codex_image import generate
P=ROOT/'ai_videos/edu_videos/tansuo/t01_inside_a_chip'
C=P.parent/'_shared/cast'
name=sys.argv[1]
base='电影写实科普探索故事板，横幅16:9。第1参考只用于林：低发髻、灰外套琥珀黄袖口、白内搭，唯一圆形黑表在左腕。第2参考只用于凯：卷棕发、深蓝连帽衫、米色斜肩带。只画这两位固定虚构成年人物，第三参考用于本片质感与环境。自然神态，人物正在观察和尝试，不对镜头讲课。色彩有层次、电影光照，不是教材、白底信息图或电路图。不要文字、公式、箭头、数字、N/P符号或技术标签。'
choices={
 'overpass':('P06.png','把芯片层层叠叠的铜色导线短暂联想成生活里的立交桥：主景依然是高低分开的金属导线和淡灰实体绝缘材料，在画面中部浮现一小块清晰可懂的两层道路联想，极少量小汽车分别在不同高度通过，两条路交叉但互不相接。道路仅是半透明小幅想象窗口，不铺满整片芯片，不画导电桥墩。林与凯在前景安全观察平台看向这块联想，凯略带认出来的笑意，林顺他的视线看。画面仍有真实导线背景，观众一眼分清联想与实体。'),
 'magnet':('frames/switch_realization_r2.png','两人站在芯片内部观察平台上，一个小型演示台在前景。凯右手拿红色小马蹄磁铁，靠近一块竖直完整的透明玻璃板左侧；只有一枚金属回形针贴在玻璃另一侧，隔着玻璃与磁铁对齐，两者绝不接触。玻璃边缘和底部支架清晰可辨。林在右侧看着这个小实验，左腕表清晰。近景强调磁铁、完整玻璃与另一侧那一枚回形针的空间关系。背景为虚化的纳米结构模型，不是课室或全新书房。没有磁力线、没有回形针链、没有球桥、没有电子从栅穿过去。'),
 'teamwork':('P10.png','镜头在写实纳米结构模型中拉开：前景左侧是林和凯的背面及三分之二侧脸，两人共同望向远方。面前一个真实质感的环绕栅纳米片器件与旁边成组器件通过多层金属互连联系，远方延伸许多组相似结构，有清晰大小透视。选择少量不同区域以很克制的冷白蓝光显出正在协作的活动，其他区域保持暗；不是所有开关同步一起发光。材料与导线实体真实有层次，不是印刷电路符号，不画电流箭头，不画一颗光球跑遍电路，没有屏幕和文字。光效只是状态示意，不是粒子沿路飞驰。'),
 'pixels':('frames/switch_realization_r2.png','林与凯仍站在芯片内部观察平台，林左腕神奇表旁打开一扇矩形观察窗口。窗口中是手机屏幕的极近距离彩色像素，许多红绿蓝小点亮度各异，逐渐共同组成一片简单绿色叶子的图案；不显示手机品牌、文字或实际界面。两人看着窗口，凯露出认出图案的惊喜，林自然微笑。窗口与芯片实体背景明显分开，表示看外面的结果，不让人以为屏幕嵌在晶体管里面。画面下方远景留有多级实体互连延伸，绝不画单一开关直连像素的示意线。没有科普版面、分栏、箭头或电路符号。')}
ref,prompt=choices[name]
refs=[C/'lin/turnaround.png',C/'kai/turnaround.png',P/'storyboard'/ref]
suffix=sys.argv[2] if len(sys.argv)>2 else 'v4'
out=P/f'storyboard/frames/public_{name}_{suffix}.png'
prompt=base+'\n'+prompt
out.with_suffix('.prompt.txt').write_text(prompt,encoding='utf-8')
result=RequestLog(P).invoke('codex_imagegen','image_gen',{'prompt':prompt,'refs':refs,'out':out,'authorization':'用户要求用生动动画与比喻替代过多电路图，允许镜头增删及必要故事板重生成，follow-up078'},lambda:generate(out,prompt,refs,timeout=900))
out.with_suffix('.receipt.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,default=str),encoding='utf-8')
print(out,flush=True)
