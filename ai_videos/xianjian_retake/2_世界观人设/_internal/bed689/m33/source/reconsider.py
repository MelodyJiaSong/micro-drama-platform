"""Resume exactly the original isolated review to adjudicate a disputed reading. Keep verdict and audit files intact."""
from pathlib import Path
import sys
sys.argv[1:]=['photos01_reply']
exec(Path(__file__).with_name('challenge.py').read_text('utf-8-sig').split('with tempfile.TemporaryDirectory(prefix=')[0])
initial=load(w/'photos01/audit.json');thread=initial['thread']
f=w/'m4';m=load(f/'yuhang_measure.json')
keys=('reverse','plan','side','front')
imgs=[f/'inspection/yuhang'/f'{k}.jpg' for k in keys]
doc=f"""请回看你本会话前三轮实操及对照片 4～8 的判断。原判保留，本次专门反证审查中涉及透视、方向、帧号和逻辑的地方。有四张新增佐证，依次是同一 Blender 模型的反打、正俯视、横拍、正向，模型仅用于交叉检查物件相对位置；不能据此断言定装照也完全一致。房间平面北窗朝上，x 从西至东增加，y 从南至北增加。交叉核验相机视线和图像局部左右，尤其图 5 反打相对图 8 俯视，图 6 物件排列和间距，挂巾在门的哪一侧、两扇窗分布、角落与窗的位置。下面为同一模型的相机投影实测结果，图左上为 0,0，图右下为 1,1。反向 {m['framePoints']['reverse']}，侧向 {m['framePoints']['side']}。请你自行复算，逐项写明保留或更正的原判断、仍存的实质差异、可见的修法。无须顾及作者的立场，也无须坚持旧判断。只输出中文补充审查，不要用工具。"""
with tempfile.TemporaryDirectory(prefix='pal98_recheck_')as temp:
 t=Path(temp);result=turn(0,doc,imgs)
source.mkdir(exist_ok=False)
for dest in [review/'output.md',source/'independent.md']:shutil.copyfile(review/'0/output.md',dest)
log(source/'audit.json',dict(thread=thread,review=str(review.relative_to(root)),report=sha(review/'output.md'),inputs=load(review/'0/request.json')['images'],reviewed=initial['report']))

