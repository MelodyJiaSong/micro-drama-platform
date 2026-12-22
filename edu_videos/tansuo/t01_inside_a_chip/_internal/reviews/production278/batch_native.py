"""Bounded production batch: single submit, existing-ID collection, remote ASR.
No generation retries. Explicit download failures may recover the same ID.
"""
import hashlib,json,subprocess,sys,time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[5];P=ROOT/'edu_videos/tansuo/t01_inside_a_chip'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def command(script,*args):return subprocess.run([sys.executable,'-X','utf8',str(HERE/script),*args],capture_output=True,text=True,encoding='utf8')
def submit(shot):
    folder=P/'renders/production278/native'/shot
    if not (folder/'state.json').exists():
        result=command('native_jobs.py','submit',shot)
        if result.returncode:raise RuntimeError(shot+' submit uncertain/failed; preserve original request: '+result.stderr[-800:])
    state=read(folder/'state.json')
    if not state.get('receipt',{}).get('submit_id'):raise RuntimeError(shot+' has no accepted ID; do not resubmit')
    return state
def poll(shot):
    folder=P/'renders/production278/native'/shot
    if (folder/'video.mp4').exists() and read(folder/'state.json').get('status')=='downloaded_candidate':return 'collected'
    result=command('native_jobs.py','query',shot)
    if result.returncode:raise RuntimeError(shot+' query error: '+result.stderr[-700:])
    state=read(folder/'state.json');status=state['status']
    if status in {'fail','failed','error','cancelled','canceled'}:raise RuntimeError(shot+' terminal generation '+status+'; do not resubmit')
    if status=='success':
        result=command('native_jobs.py','download',shot)
        if result.returncode:
            errors=folder/'download_errors';errors.mkdir(exist_ok=True);stamp=str(int(time.time()));record={'time':stamp,'stderr':result.stderr,'action':'retry download of same original ID only; never regenerate'}
            video=folder/'video.mp4'
            if video.exists():
                check=subprocess.run(['ffmpeg','-v','error','-xerror','-err_detect','explode','-i',str(video),'-f','null','-'],capture_output=True)
                if check.returncode:
                    record['partial_sha256']=hashlib.sha256(video.read_bytes()).hexdigest();video.rename(errors/('partial_'+stamp+'.mp4'))
            write(errors/(stamp+'.json'),record)
            return 'download_failed_same_id_recovery_pending'
        return 'collected'
    return status

manifest=read(HERE/'manifest.json');remaining=[t['shot']for t in manifest['tasks']if t['shot']not in {'v7_01','v7_14','v7_23'}]
pilot_files=['pilot_v7_01_retry1.json','pilot_v7_23.json','pilot_structure_assets.json']
for name in pilot_files:assert not read(HERE/name)['blockers'],name
for sid in ['v7_01_retry1','v7_14','v7_23']:assert read(P/'renders/production278/native'/sid/'analysis/analysis.json')['similarity']==1.0
state={'version':'production278','remaining_shots':remaining,'max_inflight':4,'pilot_evidence':pilot_files,'pilot_note':'3 representative output text checks exact; visible performance/geometry passed within declared sampled scope; no hearing/continuous playback claim','tasks':{},'generation_retries':'none in this batch; v7_01 localized retry already separately gated'}
active=[];pending=list(remaining);analysis={};analyzed=set();start=time.monotonic();workers=ThreadPoolExecutor(max_workers=2)
for sid in list(pending):
    folder=P/'renders/production278/native'/sid;video=folder/'video.mp4'
    if video.exists()and(folder/'state.json').exists():
        saved=read(folder/'state.json')
        if saved.get('status')=='downloaded_candidate':
            state['tasks'][sid]={'submit_id':saved['receipt']['submit_id'],'status':'collected','credit_count':saved['receipt'].get('credit_count')}
            pending.remove(sid);report=folder/'analysis/analysis.json'
            if report.exists()and read(report).get('video_sha256')==hashlib.sha256(video.read_bytes()).hexdigest():state['tasks'][sid]['analysis_status']='complete';analyzed.add(sid)
            else:analysis[sid]=workers.submit(command,'analyze_native.py',sid)
while pending or active or any(not f.done()for f in analysis.values()):
    if time.monotonic()-start>7200:raise RuntimeError('Batch deadline; recover existing IDs, never resubmit')
    pause=HERE/'batch_pause.json';paused=pause.exists()and read(pause).get('active')
    slots=0 if paused else min(4-len(active),len(pending))
    if slots:
        incoming=pending[:slots]
        # The provider uploader failed concurrent shared-reference uploads before
        # generation. Submit serially; accepted native jobs still render in parallel.
        receipts=[submit(sid)for sid in incoming]
        for sid,receipt in zip(incoming,receipts):state['tasks'][sid]={'submit_id':receipt['receipt']['submit_id'],'status':receipt['status'],'credit_count':receipt['receipt'].get('credit_count')};active.append(sid);pending.remove(sid)
        write(HERE/'batch_state.json',state);print(json.dumps({'accepted_new':incoming,'pending':len(pending),'inflight':len(active)},ensure_ascii=False),flush=True)
    if active:
        with ThreadPoolExecutor(max_workers=3)as pool:statuses=list(pool.map(poll,active))
        for sid,status in zip(list(active),statuses):
            state['tasks'][sid]['status']=status
            if status=='collected':
                active.remove(sid)
                if sid not in analysis:analysis[sid]=workers.submit(command,'analyze_native.py',sid)
    for sid,future in analysis.items():
        if future.done()and sid not in analyzed:
            result=future.result();state['tasks'][sid]['analysis_status']='complete'if not result.returncode else'error'
            state['tasks'][sid]['analysis_output']=result.stdout[-4000:];state['tasks'][sid]['analysis_error']=result.stderr[-3000:]
            analyzed.add(sid)
    state.update(pending=pending,active=active,analyzed=len(analyzed),elapsed_seconds=round(time.monotonic()-start),status='running'if pending or active else'collecting_analysis')
    write(HERE/'batch_state.json',state)
    print(json.dumps({'collected':sum(v['status']=='collected'for v in state['tasks'].values()),'inflight':len(active),'pending':len(pending),'analyzed':len(analyzed),'paused':paused},ensure_ascii=False),flush=True)
    if pending and len(active)<4 and not paused:continue
    if not pending and not active and all(f.done()for f in analysis.values()):break
    time.sleep(35)
workers.shutdown();state['status']='batch_collected_pending_actual_take_review';write(HERE/'batch_state.json',state)
print('All batch submissions collected; independent actual take review and editing remain.',flush=True)
