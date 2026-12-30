"""Poll existing IDs and download once. Never submits or retries generation."""
import argparse,json,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[5];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def collect(shot):
    folder=P/'renders/production278/native'/shot;state=read(folder/'state.json')
    if (folder/'video.mp4').exists():return 'downloaded_candidate'
    sid=state.get('receipt',{}).get('submit_id')
    if not sid:raise RuntimeError('No accepted ID for '+shot+'; recover original request, no submit')
    subprocess.run([sys.executable,'-X','utf8',str(HERE/'native_jobs.py'),'query',shot,'--manifest',args.manifest],check=True,capture_output=True,text=True,encoding='utf8')
    state=read(folder/'state.json');status=state['status']
    if status=='success':
        subprocess.run([sys.executable,'-X','utf8',str(HERE/'native_jobs.py'),'download',shot,'--manifest',args.manifest],check=True,capture_output=True,text=True,encoding='utf8')
        return read(folder/'state.json')['status']
    if status in {'fail','failed','error','cancelled','canceled'}:raise RuntimeError(shot+' terminal '+status+'; no auto retry')
    return status
ap=argparse.ArgumentParser();ap.add_argument('shots',nargs='+');ap.add_argument('--manifest',default='manifest.json');args=ap.parse_args();pending=list(args.shots);deadline=time.monotonic()+5400
while pending:
    with ThreadPoolExecutor(max_workers=3) as pool:results=list(pool.map(collect,pending))
    print(json.dumps(dict(zip(pending,results)),ensure_ascii=False),flush=True)
    pending=[s for s,status in zip(pending,results)if status!='downloaded_candidate']
    if not pending:break
    if time.monotonic()>deadline:raise RuntimeError('Query deadline reached; original IDs preserved, do not submit again')
    time.sleep(45)
print('All existing requested IDs collected, analysis is separate.',flush=True)
