from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
from annotations import overlays

P=Path(__file__).resolve().parents[3]
OUT=Path(__file__).parent/'layout_samples_v2'
OUT.mkdir(exist_ok=True)
plan=json.loads((P/'storyboard/plan_v7.json').read_text(encoding='utf8'))
tasks=[]
for scene in plan['scenes']:
    for shot in scene['shots']:
        if shot['id'] not in {'v7_07','v7_19','v7_20','v7_24','v7_21','v7_25','v7_27','v7_22','v7_23','v7_26','v7_31'}:continue
        shot={**shot,'scene':scene['id']}
        for phase,layer in enumerate(overlays(shot)):
            tasks.append((shot,phase,layer))
def run(task):
    shot,phase,layer=task
    subprocess.run(['ffmpeg','-v','error','-y','-filter_complex_threads','1',
        '-i',str(P/'storyboard'/shot['image']),'-i',str(layer),
        '-filter_complex','[0:v]scale=1280:720:force_original_aspect_ratio=increase,crop=1280:720[b];[b][1:v]overlay',
        '-frames:v','1','-threads','1',str(OUT/f"{shot['id']}_{phase}.jpg")],check=True)
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(run,tasks))
print('generated',len(tasks))
