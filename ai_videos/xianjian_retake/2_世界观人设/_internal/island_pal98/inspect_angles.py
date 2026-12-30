"""只读校样索引：照片在左，实例工程在右。缩览不作为定装、生成参考或原件。"""
from pathlib import Path
import json,sys
from PIL import Image,ImageDraw,ImageFont

root=Path(__file__).resolve().parent
def read(path):
    return json.loads(path.read_bytes())
def grid(folder,paths,columns,name,width=460):
    height=round(width*9/16)
    count=(len(paths)+columns-1)//columns
    group=Image.new('RGB',(width*columns,(height+23)*count),(24,27,32))
    draw=ImageDraw.Draw(group)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',14)
    for i,(p,caption) in enumerate(paths):
        x,y=(i%columns)*width,(i//columns)*(height+23)
        draw.text((x+4,y+1),caption+(('  · 缺件') if not p.exists() else ''),font=font,fill=(221,223,231))
        if not p.is_file(): continue
        with Image.open(p) as im:
            im.thumbnail((width,height),Image.Resampling.LANCZOS)
            group.paste(im,(x+(width-im.width)//2,y+23+(height-im.height)//2))
    folder.mkdir(exist_ok=True,parents=True)
    group.save(folder/(name+'.jpg'),quality=93,subsampling=0)

def sheet(ver,inst,tag,card,selection):
    pairs=[]
    for n,angle in enumerate(('front','reverse','side','wide','plan')):
        hd='hd%02d'%selection[card][n]
        pairs.append((root/'photos'/hd/card/(angle+'.png'),f'{card} · {hd} · {angle}'))
        pairs.append((root/ver/('renders_'+inst+'_1152')/(card+'_'+angle+'.jpg'),f'{inst} · {ver} · {angle}'))
    grid(root/'reconciliation'/'sheets'/tag,pairs,2,card,514)

def play():
    pairs=[]
    for p in sorted((root/'returns').glob('*/*/replay.json')):
        d=read(p)
        rows=[t for t in read(p.parent/'play.json')['actions']if t.get('frame')]
        choices={0,len(rows)//3,2*len(rows)//3,len(rows)-1}
        for i in sorted(choices):
            t=rows[i]
            pairs.append((p.parent/t['frame'],f'{p.parents[1].name} / {p.parent.name}  {d["map"]} {t["uv"]}'))
    for idx in range(0,len(pairs),24):
        grid(root/'returns'/'proof',pairs[idx:idx+24],4,f'plate{idx//24+1:02}',334)

if __name__=='__main__':
    if sys.argv[1]=='walk':play()
    else:
        tag=sys.argv[1]
        stock=read(root/'picks.json')
        if (root/(tag+'_picks.json')).is_file(): stock.update(read(root/(tag+'_picks.json')))
        for spec in sys.argv[2:]:
            ver,inst,cards=spec.split(':')
            for card in cards.split(','):sheet(ver,inst,tag,card,stock)
