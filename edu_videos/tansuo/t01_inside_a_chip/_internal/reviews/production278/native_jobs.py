"""Audited versioned native video orchestration through media service only."""
import argparse, hashlib, json, os, shutil, subprocess, sys, time
from pathlib import Path
from PIL import Image,ImageOps
ROOT=Path(__file__).resolve().parents[6];sys.path.insert(0,str(ROOT))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
from tools.production_checklist import ProductionChecklist
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
def read(p):return json.loads(p.read_text(encoding='utf-8-sig'))
def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def receipt(text):
    dec=json.JSONDecoder()
    for i,c in enumerate(text):
        if c!='{':continue
        try:v,_=dec.raw_decode(text[i:])
        except ValueError:continue
        if isinstance(v,dict) and ('submit_id'in v or 'gen_status'in v):return v
    return {}
def call(argv, label):
    result=RequestLog(P).invoke('media_generation_service',label,{'argv':argv,'reference_files':[RequestLog.file(p) for p in argv if isinstance(p,Path)],'attempt_of':os.environ.get('MEDIA_GENERATION_ATTEMPT'),'reference_encoding':'image upload copies: ASCII JPEG, max edge1536, quality95; original sources frozen in manifest','authorization':'好了开始你的seedance出正片吧，剪辑好了发给我看'},lambda:MediaClient().provider('transport','dreamina',tuple(argv),{}))
    return result
def main():
    parser=argparse.ArgumentParser();parser.add_argument('action',choices=['credit','submit','retry-upload','query','download']);parser.add_argument('shots',nargs='*');parser.add_argument('--manifest',default='manifest.json');args=parser.parse_args()
    if args.action=='credit':
        v=call(['user_credit'],'Dreamina credit read');write(R/'credit.json',v);print(json.dumps(v,ensure_ascii=False));return
    manifest_path=R/args.manifest;manifest=read(manifest_path)
    for task in manifest['tasks']:
        if task['shot'] not in args.shots:continue
        folder=P/'renders/production278/native'/task['shot'];folder.mkdir(parents=True,exist_ok=True)
        submit=folder/'submission.json';state=folder/'state.json'
        if args.action in {'submit','retry-upload'}:
            ProductionChecklist().gate(P)
            prior=None
            if args.action=='retry-upload':
                prior=read(state);failed=prior.get('receipt',{})
                reason=failed.get('fail_reason','').lower()
                if failed.get('gen_status')!='fail' or 'upload'not in reason or 'no file upload'not in reason or failed.get('credit_count')or(folder/'video.mp4').exists():
                    raise RuntimeError('Retry only allowed for explicit pre-generation no-file-upload failure without a credit field or output')
                if not failed.get('submit_id'):raise RuntimeError('No original failure id')
                archive=folder/'upload_attempts'/failed['submit_id'];archive.mkdir(parents=True,exist_ok=False)
                for name in ['submission.json','state.json','generation.json','prompt.txt']:
                    if(folder/name).exists():shutil.copyfile(folder/name,archive/name)
            elif submit.exists() or state.exists():raise RuntimeError('Existing/uncertain request must be recovered, never blindly resubmitted: '+task['shot'])
            for item in task['images']+task['voices']:
                if sha(ROOT/item['path'])!=item['sha256']:raise RuntimeError('Reference changed')
            promptfile=ROOT/task['prompt']
            if sha(promptfile)!=task['prompt_sha256']:raise RuntimeError('Prompt changed')
            (folder/'prompt.txt').write_text(promptfile.read_text(encoding='utf-8'),encoding='utf-8')
            generation={'task':task,'manifest_path':str(manifest_path.relative_to(ROOT)),'manifest_sha256':sha(manifest_path),'stage':'final_candidate','no_draft':'用户明确要求开始Seedance出正片，已认可当前整段预览；直接720p代表镜验收后扩展，不另出一套480p全片。','authorization':manifest['authorization']}
            if prior:generation['prior_upload_failure']=prior
            write(folder/'generation.json',generation)
            argv=['multimodal2video','--model_version='+task['model_version'],'--duration='+str(task['duration']),'--ratio='+task['ratio'],'--video_resolution='+task['video_resolution'],'--poll=0','--prompt',promptfile.read_text(encoding='utf-8')]
            pack=folder/'reference_pack';pack.mkdir(exist_ok=True);copies=[]
            for kind,items in [('image',task['images']),('audio',task['voices'])]:
                for index,item in enumerate(items,1):
                    source=ROOT/item['path']
                    if kind=='image':
                        copy=pack/(kind+str(index)+'_'+item['sha256'][:10]+'_q95_1536.jpg')
                        if not copy.exists():
                            with Image.open(source)as im:
                                im=ImageOps.exif_transpose(im).convert('RGB');im.thumbnail((1536,1536),Image.Resampling.LANCZOS);im.save(copy,quality=95)
                    else:
                        copy=pack/(kind+str(index)+source.suffix)
                        if not copy.exists():shutil.copyfile(source,copy)
                        if sha(copy)!=item['sha256']:raise RuntimeError('Frozen audio reference pack mismatch')
                    copies.append({'kind':kind,'index':index,'source':item['path'],'source_sha256':item['sha256'],'copy':str(copy.relative_to(ROOT)),'upload_sha256':sha(copy),'transform':'RGB JPEG quality95, no crop, longest edge<=1536'if kind=='image'else'byte-identical copy'})
                    argv.extend(['--'+kind,copy])
            generation['uploaded_reference_pack']=copies;write(folder/'generation.json',generation)
            write(state,{'status':'submitting','shot':task['shot'],'manifest_sha256':sha(manifest_path),'started':time.time(),'warning':'If interrupted recover audit/request id; no automatic retry'})
            if prior:os.environ['MEDIA_GENERATION_ATTEMPT']=prior['receipt']['submit_id']
            try:v=call(argv,'multimodal2video')
            except Exception as e:write(state,{'status':'unknown','error':str(e),'shot':task['shot']});raise
            finally:
                if prior:os.environ.pop('MEDIA_GENERATION_ATTEMPT',None)
            write(submit,v);r=receipt(v.get('stdout',''));write(state,{'shot':task['shot'],'status':r.get('gen_status','unknown'),'receipt':r,'returncode':v.get('returncode')})
            generation['receipt']=r;generation['credit_count']=r.get('credit_count');write(folder/'generation.json',generation)
            print(json.dumps({'shot':task['shot'],'returncode':v.get('returncode'),'receipt':{k:r.get(k) for k in ['submit_id','gen_status','credit_count','estimated_remaining_seconds']},'stderr':v.get('stderr','')[-500:]},ensure_ascii=False),flush=True)
        else:
            s=read(state);r=s.get('receipt')or receipt(read(submit).get('stdout',''));sid=r.get('submit_id')
            if not sid:raise RuntimeError('No submit_id: '+task['shot'])
            argv=['query_result','--submit_id='+str(sid)]
            # Service returns signed remote media URLs; download separately through
            # the same audited transport, not filesystem paths on the server.
            v=call(argv,'query_result');write(folder/'query_latest.json',v);q=receipt(v.get('stdout',''))
            s.update(status=q.get('gen_status',s.get('status')),query=q);write(state,s)
            if args.action=='download':
                urls=[]
                def walk(x):
                    if isinstance(x,dict):
                        for k,val in x.items():
                            if isinstance(val,str) and val.startswith('http') and ('.mp4' in val or k in {'video_url','download_url','url'}):urls.append(val)
                            else:walk(val)
                    elif isinstance(x,list):
                        for a in x:walk(a)
                walk(q)
                if not urls:raise RuntimeError('No completed media URL; inspect receipt without resubmit')
                url=urls[0];dest=folder/'video.mp4'
                if not dest.exists():RequestLog(P).download('dreamina',url,dest,timeout=300)
                subprocess.run(['ffmpeg','-v','error','-xerror','-err_detect','explode','-i',str(dest),'-f','null','-'],check=True)
                s.update(status='downloaded_candidate',video=str(dest.relative_to(ROOT)),video_sha256=sha(dest));write(state,s)
            print(json.dumps({'shot':task['shot'],'status':s['status'],'query':{k:q.get(k) for k in ['submit_id','gen_status','credit_count','estimated_remaining_seconds','queue_info']},'stderr':v.get('stderr','')[-400:]},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
