from pathlib import Path
import hashlib,json
from PIL import Image,ImageOps
from annotations import overlays

P=Path(__file__).resolve().parents[3]
R=Path(__file__).resolve().parent
OUT=R/'design_samples';OUT.mkdir(exist_ok=True)
plan=json.loads((P/'storyboard/plan_v7.json').read_text(encoding='utf8'))
selected={'v7_18','v7_19','v7_20','v7_24','v7_21','v7_25','v7_27','v7_30','v7_32','v7_26','v7_31'}
rows=[]
for scene in plan['scenes']:
    for source in scene['shots']:
        if source['id'] not in selected:continue
        shot={**source,'scene':scene['id']}
        base=ImageOps.fit(Image.open(P/'storyboard'/shot['image']).convert('RGBA'),(1280,720),method=Image.Resampling.LANCZOS)
        for state,layer in enumerate(overlays(shot)):
            output=OUT/f"{shot['id']}_{state}.jpg"
            Image.alpha_composite(base,Image.open(layer).convert('RGBA')).convert('RGB').save(output,quality=96)
            rows.append({'shot':shot['id'],'state':state,'file':output.name,'sha256':hashlib.sha256(output.read_bytes()).hexdigest()})
(R/'design_samples.json').write_text(json.dumps(rows,indent=2)+'\n',encoding='utf8')
print('created',len(rows),'layout samples')
