import json,hashlib
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path('edu_videos/tansuo/t11_inside_an_artery');OUT=ROOT/'reviews/english215r2/raw_visual'
def record(key,observation,status='PASS_SAMPLED_RAW_VISUAL',blockers=None,limits=None):
 q=OUT/key;d=json.loads((q/'sampling.json').read_text(encoding='ascii'));d.update({'worker_id':'/root/en211_visual','reviewed_at':datetime.now(timezone.utc).isoformat(),'status':status,'observation':observation,'blockers':blockers or [],'review_limits':limits or ['Six evenly spaced still samples only; not continuous playback.','Raw footage has no final subtitles. No audio heard or lip-sync accepted.'],'audio_listened':False,'uninterrupted_motion_viewed':False,'final_movie_accepted':False,'case_report_frozen':True});(q/'review.json').write_text(json.dumps(d,ensure_ascii=True,indent=2)+'\n',encoding='ascii')
