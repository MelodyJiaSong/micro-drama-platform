from PIL import Image,ImageDraw
from pathlib import Path
import json,inspect
from tools.preview_handoff import same_pixels
scene="核对范围为一间客房的两张上传图。左栏摆家具，右栏给出房间外观，另附已经选好的客房原图。"
specs=[("appearance-slot","选好的客房外观图被换成了模型图吗？",scene,
"制作方已指定一张必须原样上传的外观图，并明确了它在资料包里的位置。",
"左栏的简图能交代床在哪里。右栏又放了一张简图，模型看不到选好的木纹、窗光和布料。",
"左栏可以用简图。右栏要放选定的客房原图，让模型看见房间实际的样子。",
"只对照右栏和定稿图。尺寸以及每个像素都相同才放行，改文件名不影响结果。",
"左栏保留站位简图，右栏与定稿客房图逐像素相同。",
"右栏也是模型图，选好的房间外观丢了。",
"没有指定原图、允许重绘、裁切或重新压缩时不适用。此项不评判画面是否好看。",
"室内戏需要指定房间的原图，另有家具位置图。","产品短片要求原样使用指定包装照片，另有展示台摆位图。","appearance")]
bodies=['appearance']
def fixture(folder, idx):
    source=json.loads(Path(__file__).with_name('pool.json').read_bytes())['bg18']
    ref=Image.open(source).convert("RGB").resize((480,270),Image.Resampling.LANCZOS)
    ref.save(folder/'reference.png')
    def mock(colors):
        card=Image.new("RGB",ref.size,colors[0])
        draw=ImageDraw.Draw(card)
        draw.polygon([(0,0),(55,40),(55,170),(0,270)],colors[3])
        draw.polygon([(480,0),(402,40),(402,170),(480,270)],colors[3])
        draw.polygon([(0,270),(55,170),(402,170),(480,270)],colors[1])
        draw.rectangle((90,56,210,145),fill=colors[2],outline=colors[3],width=6)
        draw.rectangle((291,42,395,170),colors[3])
        draw.polygon([(296,145),(390,145),(455,215),(249,215)],colors[4])
        draw.rectangle((249,215,455,248),colors[3])
        draw.rectangle((92,154,102,212),colors[3]);draw.rectangle((172,154,182,212),colors[3])
        draw.ellipse((72,135,202,160),colors[4])
        return card
    card=Image.new("RGB",(960,270))
    card.paste(mock(['#c5ccd0','#879395','#ecf4ff','#728285','#8fbd96']))
    card.paste(ref if idx else mock(['#d6bf9d','#bc916e','#faf5d6','#85603d','#dfa760']),(480,0))
    card.save(folder/'picture.png')
runner='''from pathlib import Path
import json
from PIL import Image


'''+inspect.getsource(same_pixels)+'''

def check(folder: Path) -> bool:
    with Image.open(folder / "picture.png") as pair, Image.open(folder / "reference.png") as approved:
        if pair.width % 2 or pair.n_frames != 1 or approved.n_frames != 1:
            raise ValueError("需要两栏等宽的单帧图和一张定稿图")
        return same_pixels(pair.crop((pair.width // 2, 0, pair.width, pair.height)), approved)
'''
main='''
if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ("before", "after")}))
'''
