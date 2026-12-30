"""Native video annotation layers; source artwork remains unchanged."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
import math

P=Path(__file__).resolve().parents[3]
ROOT=P.parents[2]
FONTS=ROOT/'.cache/fonts/misans'
OUT=P/'renders/production278/native_annotations'
AMBER=(255,201,99,255)
WHITE=(245,248,252,255)
BOX=(9,20,35,238)
REGIONS={
 'rules':(425,185,155,70),
 'remember':(594,385,176,88),
 'picture':(753,278,164,77),
 'photo':(605,188,134,72),
 'recognize':(808,390,150,75),
}
LABELS={
 'rules':('按程序做计算',(370,133)),
 'remember':('片内缓存（示意）',(440,565)),
 'picture':('按新位置算画面',(980,385)),
 'photo':('调整颜色和明暗',(610,130)),
 'recognize':('认出人和东西',(795,610)),
}

def font(size):return ImageFont.truetype(str(FONTS/'MiSans-Semibold.ttf'),size)
def box(draw,xy,text,size=26,fill=AMBER):
    f=font(size);b=draw.textbbox((0,0),text,font=f);w=b[2]-b[0]+26;h=size+22
    x,y=xy;draw.rounded_rectangle((x,y,x+w,y+h),radius=8,fill=BOX,outline=fill,width=2)
    draw.text((x+13,y+5),text,font=f,fill=WHITE)
    return x,y,w,h
def arrow(draw,start,end,color=AMBER,width=4):
    draw.line([start,end],fill=color,width=width)
    ang=math.atan2(end[1]-start[1],end[0]-start[0]);length=12
    draw.polygon([end,(end[0]-length*math.cos(ang-.5),end[1]-length*math.sin(ang-.5)),(end[0]-length*math.cos(ang+.5),end[1]-length*math.sin(ang+.5))],fill=color)
def highlight(draw,key,label=True):
    x,y,w,h=REGIONS[key];draw.rounded_rectangle((x,y,x+w,y+h),radius=8,outline=AMBER,width=5)
    if label:
        text,xy=LABELS[key];bx,by,bw,bh=box(draw,xy,text)
        end=(x+w/2,y+h/2)
        start=(bx+bw/2,by+bh if by<y else by)
        arrow(draw,start,end)
def game(draw,state=0):
    x,y=968,112;w,h=286,182
    draw.rounded_rectangle((x,y,x+w,y+h),radius=10,fill=BOX,outline=(146,165,190,255),width=2)
    draw.text((x+12,y+8),'游戏里：按 → 前进一步',font=font(19),fill=WHITE)
    cell=39;gx=x+29;gy=y+47
    for row in range(2):
        for col in range(5):
            color=(45,59,75,255) if (row,col)!=(1,4) else (128,136,146,255)
            draw.rectangle((gx+col*cell,gy+row*cell,gx+(col+1)*cell-3,gy+(row+1)*cell-3),fill=color)
    col=2 if state>=2 else 1
    if state<2:draw.rectangle((gx+2*cell,gy+cell,gx+3*cell-3,gy+2*cell-3),outline=(97,238,158,255),width=3)
    cx=gx+col*cell+18;cy=gy+cell+18
    draw.ellipse((cx-10,cy-10,cx+10,cy+10),fill=AMBER)
    label=['前面没墙，可以走','可暂存常用信息','按新位置画出来'][min(state,2)]
    draw.text((x+16,y+137),label,font=font(22),fill=WHITE)
def overlays(shot):
    key=shot.get('annotation_key',shot['id'])
    count=2 if key in {'v7_09','selected','cache_vs_ram','manufacturing_recap'} else 1
    paths=[]
    for state in range(count):
        im=Image.new('RGBA',(1280,720),(0,0,0,0));d=ImageDraw.Draw(im)
        if shot['scene']!='c01':
            d.rounded_rectangle((670,678,1265,711),radius=7,fill=BOX)
            footer='同一块硅内分工示意 · 位置不代表真实版图' if shot['scene'] in {'c04','c05','c06','c07'} else '放大示意 · 光迹用于说明'
            d.text((682,682),footer,font=font(20),fill=WHITE)
        if key in REGIONS:
            highlight(d,key)
            if key in {'rules','picture'}:game(d,0 if key=='rules' else 2)
            if key=='remember':
                box(d,(935,125),'片内的小快存储',23)
                box(d,(935,184),'暂存一些信息',23)
        elif key=='cooperation':
            for region in ['rules','remember','picture']:highlight(d,region)
            game(d,2)
        elif key=='program_rules':
            d.rounded_rectangle((700,125,1250,365),radius=10,fill=BOX,outline=AMBER,width=2)
            for y,text in [(140,'游戏规则举例'),(193,'遇到墙，不能穿过去'),(241,'前面空着，可以前进一步'),(301,'这些规则由人写进程序')]:
                d.text((720,y),text,font=font(28),fill=WHITE)
        elif key=='cache_vs_ram':
            if state==0:
                highlight(d,'remember')
                d.rounded_rectangle((925,115,1255,316),radius=10,fill=BOX,outline=AMBER,width=2)
                for y,text in [(130,'手机标的运行内存'),(175,'通常是另外的芯片'),(232,'这里的片内缓存'),(273,'容量小得多')]:
                    d.text((941,y),text,font=font(23),fill=WHITE)
            else:highlight(d,'picture');game(d,2)
        elif key=='selected':
            highlight(d,'rules' if state==0 else 'photo')
            highlight(d,'picture' if state==0 else 'recognize',label=False)
            box(d,(440,590),'做什么事，就用适合的部分',25)
        elif key=='parallel':
            highlight(d,'picture');box(d,(390,125),'有些颜色可以分开一起算',26)
            d.rounded_rectangle((970,105,1256,280),radius=9,fill=BOX,outline=WHITE,width=2)
            d.text((980,116),'游戏画面中的几小块（示意）',font=font(18),fill=WHITE)
            for i,c in enumerate([(246,123,106,255),(112,212,171,255),(121,177,244,255)]):
                d.rectangle((985+i*84,155,1047+i*84,217),fill=c,outline=WHITE,width=2)
            d.text((982,235),'这几处，可以同时算',font=font(21),fill=WHITE)
        elif key=='summary':
            box(d,(420,565),'同一颗芯片里，开关和连线配合',25)
        elif key=='manufacturing_recap':
            if state:box(d,(910,105),'结构回看',25)
        elif key=='switches_and_lines':
            box(d,(820,105),'下面：很多小开关',25)
            box(d,(820,160),'上面：连接它们的线',25)
        elif key=='v7_07':
            box(d,(390,120),'上方：连线',28);arrow(d,(560,168),(760,300))
            box(d,(420,560),'脚下：很多小开关',28);arrow(d,(700,590),(837,608));d.rounded_rectangle((794,566,907,628),radius=8,outline=AMBER,width=4)
        elif key=='v7_09':
            d.rounded_rectangle((430,125,850,320),radius=10,fill=BOX,outline=AMBER,width=2)
            d.text((450,139),'原理示意：用电控制',font=font(25),fill=WHITE)
            arrow(d,(640,188),(640,234))
            d.line([(470,254),(610,254)],fill=WHITE,width=7)
            d.rectangle((610,231,670,278),fill=AMBER if state else (55,67,82,255),outline=WHITE,width=2)
            d.line([(670,254),(810,254)],fill=AMBER if state else (70,80,95,255),width=7)
            d.text((600,283),'通' if state else '不通',font=font(26),fill=WHITE)
            d.rounded_rectangle((530,559,845,665),radius=12,outline=AMBER,width=4)
        elif key=='v7_11':
            box(d,(650,530),'这根小柱把上下接通',27);arrow(d,(890,530),(959,375))
            d.rounded_rectangle((912,215,1012,490),radius=12,outline=AMBER,width=4)
        elif key=='v7_14':
            d.ellipse((610,290,795,465),outline=AMBER,width=5)
            d.ellipse((855,200,1080,540),outline=(105,236,161,255),width=5)
            box(d,(340,565),'中间隔着，不通',27);arrow(d,(590,565),(690,465))
            box(d,(860,590),'专门连接处能通',27,fill=(105,236,161,255));arrow(d,(952,590),(985,540),color=(105,236,161,255))
        elif key=='one_die':
            d.rounded_rectangle((345,155,1080,555),radius=24,outline=AMBER,width=3)
            box(d,(385,115),'同一块硅上的电路（示意）',27)
        elif key=='v7_19':
            highlight(d,'rules');highlight(d,'picture');game(d,0)
        path=OUT/shot['id']/f'{state:02}.png';path.parent.mkdir(parents=True,exist_ok=True);im.save(path);paths.append(path)
    return paths

def command(shot,image,segment,duration):
    layers=overlays(shot)
    boundaries=[duration*i/len(layers) for i in range(len(layers)+1)]
    spoken=shot.get('lines',[])
    if spoken and len(layers)>1:
        first=spoken[0]
        # Keep the change inside the explanatory turn; the following question
        # should not trigger a delayed demonstration.
        if shot.get('annotation_key',shot['id'])=='v7_09':
            boundaries=[0,first['start']+.55*(first['end']-first['start']),duration]
        elif shot.get('annotation_key')=='cache_vs_ram':
            ratio=shot.get('annotation_switch_ratio',.6)
            boundaries=[0,first['start']+(first['end']-first['start'])*ratio,duration]
    # Composite the native video labels once per state, then repeat stills.
    # This avoids decoding and blending several large PNGs on every frame.
    background=ImageOps.fit(Image.open(image).convert('RGBA'),(1280,720),method=Image.Resampling.LANCZOS)
    entries=[]
    for i,layer in enumerate(layers):
        composite=layer.with_name(f'composite_{i:02}.jpg')
        Image.alpha_composite(background,Image.open(layer).convert('RGBA')).convert('RGB').save(composite,quality=96)
        entries.extend([f"file '{composite.as_posix()}'",f'duration {boundaries[i+1]-boundaries[i]:.6f}'])
    entries.append(f"file '{composite.as_posix()}'")
    listing=layers[0].parent/'states.ffconcat';listing.write_text('\n'.join(entries)+'\n',encoding='utf8')
    args=['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i',str(listing),
        '-vf','fps=24,scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,setsar=1,format=yuv420p','-frames:v',str(round(duration*24)),
        '-c:v','libx264','-profile:v','main','-level:v','3.1','-preset','veryfast','-crf','20','-threads','2',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
        '-video_track_timescale','24000','-an','-movflags','+faststart',str(segment)]
    return args
