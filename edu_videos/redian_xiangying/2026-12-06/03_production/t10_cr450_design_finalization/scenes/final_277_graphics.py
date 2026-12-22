from pathlib import Path
import json,importlib.util
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parents[1];REPO=P.parents[4];V=P/'_internal/subtitle_280'
s=importlib.util.spec_from_file_location('design',P/'scenes/render_visual_r6.py');b=importlib.util.module_from_spec(s);s.loader.exec_module(b)
frames=json.loads((P/'production/design_frames_jinghu_r4.json').read_text(encoding='utf-8'))

def overlay(n,lang):
    im=b.shade(Image.new('RGBA',(1080,1920),(0,0,0,0)));d=ImageDraw.Draw(im)
    def text(x,y,s,size,color=b.WHITE,bold=False):b.wrapped(d,(x,y),s,size,color,bold)
    for block in frames[lang][n]['blocks']:
        cls=block['cls'];value=block['text']
        if cls=='diagram':continue
        if cls=='source' and n in [1,12]:value='AI生成示意 · Seedance' if lang=='zh' else 'AI-generated illustration / Seedance'
        if n==2:
            if value in ['CR400资料照','CR400 archive photo']:value='AI空间示意' if lang=='zh' else 'AI spatial illustration'
            if cls=='source':value='里程：国家铁路局 · AI空间与匀速示意' if lang=='zh' else 'NRA distance / AI spatial and speed illustration'
        amber=cls=='body' and (block['px']>=72 or n==3 or (n==4 and '→' in value))
        y=block['y']
        if cls=='source' and y>1400:y=380
        elif cls=='body':
            if n in [8,9,10] and y>=1300:y-=30
            if n in [0,1,6,7] and y>=1250:y-=200
            elif n in [3,4,11,12] and y>=1250:y-=150
            elif n==5 and y>=1400:y-=70
        text(block['x'],y,value,block['px'],b.AMBER if amber else b.WHITE,cls=='h1' or amber)
    if n==2:
        path=[(310,530),(370,630),(450,700),(530,810),(700,935)]
        d.line(path,fill=(5,15,25,230),width=24);d.line(path,fill=(255,204,121,255),width=10)
        for x,y in [path[0],path[-1]]:d.ellipse((x-14,y-14,x+14,y+14),fill=b.WHITE)
        text(90,440,'北京' if lang=='zh' else 'Beijing',48);text(730,910,'上海' if lang=='zh' else 'Shanghai',48)
        text(65,1005,'1318公里' if lang=='zh' else '1,318 km',44);text(65,1070,'350 → 400 km/h',44)
        text(65,1150,'约省28分钟' if lang=='zh' else '≈28 min',100,b.AMBER,True)
    if n in [9,10]:
        b.rulers(d);text(65,570,'CR400: 350 → 0',48);text(65,875,'CR450: 400 → 0',48);text(770,1080,'km/h',40)
        text(65,1120,'≤6500米' if lang=='zh' else '≤6,500 m',112,b.AMBER,True)
        d.line((955,1100,955,1225,610,1225),fill=(255,245,220,255),width=6)
        if n==10:d.line((885,420,885,330),fill=b.AMBER,width=10);d.polygon([(865,350),(885,320),(905,350)],fill=b.AMBER)
    return im

def main():
    out=V/'overlays';out.mkdir(exist_ok=True);bg=V/'photo_backgrounds';bg.mkdir(exist_ok=True)
    for lang in ['zh','en']:
        (out/lang).mkdir(exist_ok=True)
        for n in range(13):overlay(n,lang).save(out/lang/f'V{n+1:02}.png')
    # Actual image layers only; typography remains a separate full-resolution overlay.
    split=Image.new('RGB',(1080,1920));split.paste(b.full_photo(P/'assets/visual_r4/e5_correct.jpg',(.65,.5),(1080,960)),(0,0));split.paste(b.full_photo(P/'assets/visual_r4/tgv.jpg',(.25,.5),(1080,960)),(0,960));split.save(bg/'V06.png')
    b.full_photo(P/'assets/visual_r4/cr400_vertical.jpg',(.45,.72)).save(bg/'V07.png')
    b.full_photo(P/'assets/staff.jpg',(.55,.5)).save(bg/'V12.png')
    print('26 transparent overlays and3 photo backgrounds ready; V03 AI identity adapted')

if __name__=='__main__':main()
