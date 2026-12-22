"""Record an explicit editorial candidate decision, never auto-pass missing takes."""
import argparse,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[6];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
read=lambda p:json.loads(p.read_text(encoding='utf8'))
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
ap=argparse.ArgumentParser();ap.add_argument('shot');ap.add_argument('--source',required=True);ap.add_argument('--report',action='append',required=True);ap.add_argument('--note',required=True);ap.add_argument('--in',dest='trim_in',type=float,default=0);ap.add_argument('--out',dest='trim_out',type=float);ap.add_argument('--annotation-key');args=ap.parse_args()
manifest=read(R/'manifest.json');ids=[t['shot']for t in manifest['tasks']];assert args.shot in ids
source=(P/args.source).resolve();assert source.is_relative_to(P/'renders')and source.is_file()
analysis=read(source.parent/'analysis/analysis.json');assert analysis['video_sha256']==sha(source)and analysis['decode']=='pass'
evidence={}
for report in args.report:
    path=R/report;assert path.is_file();evidence[path.relative_to(ROOT).as_posix()]=sha(path)
state=read(R/'take_selection.json')if(R/'take_selection.json').exists()else{'version':'native278_v1','status':'selection_in_progress','takes':{}}
entry={'status':'use_candidate','source':source.relative_to(ROOT).as_posix(),'video_sha256':sha(source),'in':args.trim_in,'reason':args.note,'evidence':evidence,'scope':'editorial candidate supported by declared machine/text and independent sampled visual evidence; no hearing/continuous playback/precise lip sync approval'}
if args.trim_out is not None:entry['out']=args.trim_out
if args.annotation_key:entry['annotation_key']=args.annotation_key
state['takes'][args.shot]=entry;state['status']='candidate_takes_selected'if set(state['takes'])==set(ids)else'selection_in_progress';state['selected']=len(state['takes'])
(R/'take_selection.json').write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
print(f"{args.shot}: candidate selected; {state['selected']}/26")
