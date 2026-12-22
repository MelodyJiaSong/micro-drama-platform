"""Short captions outside the complete picture; never point at moving geometry."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parents[3];ROOT=P.parents[2]
OUT=P/'renders/production278/band_annotations_v2'
FONTS=ROOT/'.cache/fonts/misans'
TEXT={
'v7_01':'玩游戏时，处理器在做什么？','v7_02':'走进这一颗芯片','v7_06':'进入放大示意空间',
'switches_and_lines':'密集的小开关，由上方的连线连接','v7_07':'密集的小开关，由上方的连线连接',
'v7_09':'用电控制通不通，结构不会来回动','v7_10':'小开关在下面，上面有不同高度的连线',
'v7_10b':'按一定的接法配合，一起做计算','v7_11':'竖着的小柱，把上下两层接通',
'v7_14':'交叉未必接通，要看中间有没有隔开','v7_15':'较粗的线连接远处，有些还负责送电',
'v7_16':'很多层连线，不止眼前看到的三层','v7_17':'一层放不下，就向上叠',
'one_die':'同一颗处理芯片里，不同地方有不同分工','v7_19':'分工示意：计算、画面、少量暂存',
'rules':'按游戏程序，计算能不能走、走到哪儿','remember':'片内缓存（示意）：暂存少量信息',
'program_rules':'规则由人写进程序：有墙就不能穿过去','cooperation':'按任务配合，缓存并非每次都必经',
'photo':'拍照：调整颜色和明暗，让暗处细节更清楚','recognize':'识别：认出照片里是人还是猫',
'summary':'手机还要和片外内存、屏幕配合','parallel':'有些计算能同时做，不必一处处排队',
'v7_36':'下次：看看这些东西是怎样造出来的',
}
def font(n):return ImageFont.truetype(str(FONTS/'MiSans-Regular.ttf'),n)
def overlays(shot):
    key=shot.get('annotation_key',shot['id'])
    count=2 if key in {'cache_vs_ram','manufacturing_recap'} else 1
    paths=[]
    for state in range(count):
        im=Image.new('RGBA',(1280,720),(0,0,0,0));d=ImageDraw.Draw(im)
        d.rectangle((0,666,1279,719),fill=(11,19,31,255))
        text=TEXT.get(key,'探索 · 芯片')
        if key=='cache_vs_ram':text=['片内缓存，与手机标的运行内存不同','根据人物的新位置，算出新的画面'][state]
        if key=='manufacturing_recap':text=['同一片材料上逐层制造，每层都要对准','结构回看：上下连接，也要一层层对准'][state]
        label_font=font(25);assert d.textlength(text,font=label_font)<940
        d.text((54,678),text,font=label_font,fill=(244,248,252,255))
        truth='功能/位置均为示意'if shot['scene']in{'c04','c05','c06','c07'}else'画面为放大示意'
        if shot['scene']=='c01' or key=='v7_36':truth='AI生成画面'
        d.text((1050,684),truth,font=font(16),fill=(174,188,205,255))
        assert im.crop((48,0,1232,666)).getbbox()is None
        path=OUT/shot['id']/f'{state:02}.png';path.parent.mkdir(parents=True,exist_ok=True);im.save(path);paths.append(path)
    return paths
