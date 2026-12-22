"""Extract authored panel rectangles into the existing native storyboard slots.

This is mechanical document assembly, not visual retouching. Originals and
replacement plates are retained with their request logs and SHA-256 provenance.
"""
from pathlib import Path
import hashlib, json
from PIL import Image, ImageDraw, ImageFont

DRAMA=Path(__file__).resolve().parents[1]
EP=DRAMA/'episodes/ep01'
BOARDS=EP/'_internal/boards'

def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    missing=[str(BOARDS/f's{i}_v1.png') for i in range(1,7) if not (BOARDS/f's{i}_v1.png').exists()]
    if missing: raise SystemExit('Missing plates: '+', '.join(missing))
    records=[]
    for i in range(1,7):
        source=BOARDS/f's{i}_v1.png'
        with Image.open(source) as im:
            im=im.convert('RGB'); w,h=im.size
            for j in range(1,7):
                x=(j-1)%2; y=(j-1)//2
                box=(round(x*w/2)+3,round(y*h/3)+3,round((x+1)*w/2)-3,round((y+1)*h/3)-3)
                target=EP/f'scenes/s{i}/shots/st{j}/planning/st{j}_first_frame.png'
                im.crop(box).save(target)
                records.append({'shot':f's{i}_st{j}','source':str(source.relative_to(DRAMA)),'source_sha256':sha(source),'bounds':box,'target':str(target.relative_to(DRAMA)),'image_sha256':sha(target),'status':'draft_keyframe'})
    replacements=[('corrections_v2.png',1,'s2_st1'),('corrections_v2.png',2,'s2_st5'),('corrections_v2.png',3,'s3_st6'),('corrections_v2.png',4,'s4_st6'),('corrections_v2.png',5,'s5_st2'),('corrections_v2.png',6,'s1_st1'),('s1_st5_v2.png',None,'s1_st5')]
    for name,panel,key in replacements:
        source=BOARDS/name
        if not source.exists(): raise SystemExit(f'Missing corrected plate: {source}')
        sid,stid=key.split('_'); target=EP/f'scenes/{sid}/shots/{stid}/planning/{stid}_first_frame.png'
        with Image.open(source) as im:
            im=im.convert('RGB'); w,h=im.size
            if panel is None: box=(0,0,w,h)
            else:
                x=(panel-1)%2;y=(panel-1)//2
                box=(round(x*w/2)+3,round(y*h/3)+3,round((x+1)*w/2)-3,round((y+1)*h/3)-3)
            im.crop(box).save(target)
        record=next(r for r in records if r['shot']==key)
        record.update(source=str(source.relative_to(DRAMA)),source_sha256=sha(source),bounds=box,image_sha256=sha(target))
    (EP/'_internal/frame_provenance.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    # Reader-facing overview: 36 numbered cards; individual frames retain full size.
    cell_w,cell_h=384,216; gap=10; head=76; label_h=28
    canvas=Image.new('RGB',(6*(cell_w+gap)+gap,6*(cell_h+label_h+gap)+head),(19,24,31))
    draw=ImageDraw.Draw(canvas)
    try:font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18); title=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',30)
    except OSError: font=ImageFont.load_default();title=font
    draw.text((gap,12),'同伙都是我 · 故事板 v1 · 7分30秒 / 6场36镜',font=title,fill='white')
    film=json.loads((EP/'filming.json').read_text(encoding='utf-8'))
    for i,scene in enumerate(film['content']['scenes']):
        for j,shot in enumerate(scene['shots']):
            key=f"{scene['id']}_{shot['id']}"; frame=EP/f"scenes/{scene['id']}/shots/{shot['id']}/planning/{shot['id']}_first_frame.png"
            x=gap+j*(cell_w+gap);y=head+i*(cell_h+label_h+gap)
            with Image.open(frame) as im:
                im.thumbnail((cell_w,cell_h));canvas.paste(im,(x+(cell_w-im.width)//2,y+(cell_h-im.height)//2))
            draw.text((x,y+cell_h+3),f"{key} · {shot['duration']}秒",font=font,fill=(223,228,235))
    canvas.save(EP/'故事板总览_v1.jpg',quality=92)
    manifest=json.loads((EP/'_internal/storyboard_manifest.json').read_text(encoding='utf-8'))
    manifest.update(images_status='36_keyframes_extracted',image_count=len(records),overview='故事板总览_v1.jpg')
    (EP/'_internal/storyboard_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('Extracted 36 storyboard frames, applied 7 corrected frames, built overview.')

if __name__=='__main__': main()
