"""Actual-output decode/ordered frame evidence and remote ASR; no local model."""
import argparse,difflib,hashlib,json,math,subprocess,sys,unicodedata
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
ROOT=Path(__file__).resolve().parents[6];sys.path.insert(0,str(ROOT))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
P=ROOT/'edu_videos/tansuo/t01_inside_a_chip';R=P/'_internal/reviews/production278'
def read(p):return json.loads(p.read_text(encoding='utf8'))
def write(p,d):p.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def norm(t):return ''.join(c.lower() for c in t if unicodedata.category(c)[0] in {'L','N'})
def run(a):subprocess.run(a,check=True)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('shots',nargs='+');ap.add_argument('--manifest',default='manifest.json');ap.add_argument('--folder');args=ap.parse_args();manifest=read(R/args.manifest)
    for task in manifest['tasks']:
        if task['shot'] not in args.shots:continue
        assert not args.folder or len(args.shots)==1
        folder=(P/args.folder).resolve()if args.folder else P/'renders/production278/native'/task['shot'];assert folder.is_relative_to(P/'renders');video=folder/'video.mp4';out=folder/'analysis';out.mkdir(exist_ok=True)
        probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(video)]))
        duration=float(probe['format']['duration']);run(['ffmpeg','-v','error','-xerror','-err_detect','explode','-i',str(video),'-f','null','-'])
        frames=out/'frames';frames.mkdir(exist_ok=True)
        run(['ffmpeg','-v','error','-y','-i',str(video),'-vf','fps=2,scale=640:360','-q:v','3',str(frames/'%04d.jpg')])
        paths=sorted(frames.glob('*.jpg'));pages=[];font=ImageFont.truetype(str(ROOT/'.cache/fonts/misans/MiSans-Regular.ttf'),20)
        for i in range(0,len(paths),9):
            chunk=paths[i:i+9];sheet=Image.new('RGB',(1280,400*math.ceil(len(chunk)/2)),(8,12,20));d=ImageDraw.Draw(sheet)
            for j,path in enumerate(chunk):
                x=j%2*640;y=j//2*400;sheet.paste(Image.open(path),(x,y));d.text((x+8,y+365),f"{task['shot']}  {(i+j+.5)/2:.2f}s",font=font,fill='white')
            page=out/f'sequence_{i//9+1:02}.jpg';sheet.save(page,quality=93);pages.append(str(page.relative_to(ROOT)))
        audio=out/'native_audio.m4a'
        if not audio.exists():run(['ffmpeg','-v','error','-y','-i',str(video),'-vn','-c:a','copy',str(audio)])
        transcript=out/'transcript.json'
        if not transcript.exists() or read(transcript).get('source_sha256')!=sha(audio):
            transcript=out/('transcript_'+sha(audio)[:12]+'.json')
        if not transcript.exists():
            auth='用户授权Seedance正片及剪辑，远程ASR核对当前原生素材对白；不提交预期文本，不使用本地模型。'
            RequestLog(P).invoke('media_generation_service','creation transcribe',{'source_video':RequestLog.file(video),'audio':RequestLog.file(audio),'out':transcript,'authorization':auth,'expected_text_supplied':False},lambda:MediaClient().provider_cli('creation',['transcribe','--audio',str(audio),'--out',str(transcript),'--authorization',auth]))
        tr=read(transcript);assert tr['source_sha256']==sha(audio)
        actual=tr['actual_transcription'];expected=''.join(l['text'] for l in task['lines']);e=norm(expected);a=norm(actual['text']);match=difflib.SequenceMatcher(None,e,a,autojunk=False)
        differences=[{'op':tag,'expected':e[x:y],'actual':a[u:v]} for tag,x,y,u,v in match.get_opcodes() if tag!='equal']
        charwords=[]
        for w in actual.get('words',[]):
            for ch in norm(w.get('text','')):charwords.append({'char':ch,'start':w['start'],'end':w['end']})
        wordtext=''.join(x['char'] for x in charwords);alignment=difflib.SequenceMatcher(None,e,wordtext,autojunk=False);mapping={}
        for block in alignment.get_matching_blocks():
            for j in range(block.size):mapping[block.a+j]=block.b+j
        lines=[];cursor=0
        for l in task['lines']:
            n=len(norm(l['text']));indexes=[mapping[x] for x in range(cursor,cursor+n) if x in mapping];cursor+=n
            lines.append({'id':l['id'],'speaker':l['speaker'],'text':l['text'],'start':charwords[min(indexes)]['start'] if indexes else None,'end':charwords[max(indexes)]['end'] if indexes else None,'aligned_fraction':len(indexes)/max(1,n)})
        report={'shot':task['shot'],'video_sha256':sha(video),'duration':duration,'probe':probe,'decode':'pass','frames_2fps':pages,'source_audio_sha256':sha(audio),'remote_asr':True,'actual_text':actual['text'],'expected_text':expected,'similarity':match.ratio(),'differences':differences,'lines':lines,'scope':'decode/frame coverage/remote text alignment only; not hearing, voice identity or lip sync approval','native_audio_preserved':True}
        write(out/'analysis.json',report)
        print(json.dumps({k:report[k] for k in ['shot','duration','similarity','actual_text','differences','frames_2fps']},ensure_ascii=False),flush=True)
if __name__=='__main__':main()
