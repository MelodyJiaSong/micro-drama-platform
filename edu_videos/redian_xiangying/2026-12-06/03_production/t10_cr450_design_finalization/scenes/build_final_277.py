from pathlib import Path
import json,hashlib,subprocess,os,sys
P=Path(__file__).resolve().parents[1];REPO=P.parents[4];V=P/'_internal/subtitle_280';JOBS=P/'_internal/final_277/jobs';OUT=P/'renders/subtitle_280';FPS=30
sys.path.insert(0,str(REPO))
from tools.production_checklist import ProductionChecklist

def read(q):return json.loads(q.read_text(encoding='utf-8'))
def sha(q):return hashlib.sha256(q.read_bytes()).hexdigest()
def dump(q,d):q.parent.mkdir(parents=True,exist_ok=True);q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def run(command,log):
    log.parent.mkdir(parents=True,exist_ok=True)
    with log.open('wb') as f:subprocess.run(command,cwd=P,stdout=f,stderr=f,check=True)

def source_for(n,lang,shots):
    dur=shots[n]['duration'];s=shots[n]['start'];news=P/'assets/visual_r4/cns_cr450_1080.webm'
    if n in [0,4,7]:
        begin,end={0:(4,11),4:(20.4,25.8),7:(32,37)}[n];take=min(end-begin,dur) if n!=4 else end-begin
        return {'type':'video','path':news,'start':begin,'length':take,'kind':'historical_news','source':'CNS Jan3,2025'}
    if n==1:return {'type':'video','path':JOBS/'FX01/video.mp4','start':0,'length':dur,'kind':'seedance','job':'FX01'}
    if n in [2,3]:
        total=sum(shots[k]['duration'] for k in [2,3]);offset=(s-shots[2]['start'])/total*17
        return {'type':'video','path':JOBS/'FX02/video.mp4','start':offset,'length':dur/total*17,'kind':'seedance','job':'FX02'}
    if n in [8,9,10]:
        total=sum(shots[k]['duration'] for k in [8,9,10]);offset=(s-shots[8]['start'])/total*22
        return {'type':'video','path':JOBS/'FX034/video.mp4','start':offset,'length':dur/total*22,'kind':'seedance','job':'FX034'}
    if n==12:return {'type':'video','path':JOBS/'FX05/video.mp4','start':0,'length':dur,'kind':'seedance','job':'FX05'}
    return {'type':'photo','path':P/'_internal/subtitle_279/photo_backgrounds'/f'V{n+1:02}.png','start':0,'length':dur,'kind':'photograph'}

def build_segment(n,lang,shots):
    dur=shots[n]['duration'];key=f'V{n+1:02}';folder=OUT/lang/'segments';out=folder/f'{key}.mp4';rec=out.with_suffix('.json');src=source_for(n,lang,shots);overlay=V/'overlays'/lang/f'{key}.png'
    if not src['path'].is_file() or (src.get('job') and not (src['path'].parent/'download_receipt.json').is_file()):return None
    identity={'source':str(src['path']),'source_sha256':sha(src['path']),'source_start':src['start'],'source_length':src['length'],'output_seconds':dur,'overlay_sha256':sha(overlay),'geometry':[1080,1920],'fps':FPS}
    if out.is_file() and rec.is_file() and read(rec).get('inputs')==identity:return read(rec)
    folder.mkdir(parents=True,exist_ok=True);tmp=out.with_name(out.stem+'.building.mp4')
    command=['ffmpeg','-hide_banner','-v','warning','-y','-threads','2']
    if src['type']=='video':command+=['-ss',str(round(src['start'],6)),'-t',str(round(src['length'],6)),'-i',str(src['path'])]
    else:command+=['-loop','1','-framerate',str(FPS),'-i',str(src['path'])]
    command+=['-loop','1','-framerate',str(FPS),'-i',str(overlay)]
    if src['type']=='video':bg=f"[0:v]setpts=PTS-STARTPTS,setpts={dur/src['length']:.9f}*PTS,scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,tpad=stop_mode=clone:stop_duration=0.15,trim=duration={dur},setsar=1[bg]"
    else:bg=f"[0:v]zoompan=z='min(1.035,1+on*0.00004)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d={round(dur*FPS)}:s=1080x1920:fps=30,trim=duration={dur},setsar=1[bg]"
    filt=bg+';[bg][1:v]overlay=0:0:shortest=1,format=yuv420p[v]'
    command+=['-filter_complex_threads','2','-filter_complex',filt,'-map','[v]','-an','-t',str(dur),'-r','30','-c:v','libx264','-preset','fast','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart',str(tmp)]
    run(command,V/'render_logs'/lang/f'{key}.log');tmp.replace(out)
    data={'shot':key,'start':shots[n]['start'],'duration':dur,'scene':shots[n]['scene'],'source_type':src['kind'],'source_path':src['path'].relative_to(REPO).as_posix(),'source_range':[src['start'],src['start']+src['length']],'seedance_job':src.get('job'),'video':out.relative_to(REPO).as_posix(),'sha256':sha(out),'inputs':identity};dump(rec,data);print(lang,key,'rendered',flush=True);return data

def build(lang):
    timeline=read(P/'audio/preview/jinghu_r1'/('' if lang=='zh' else 'en')/'timeline.json');shots=timeline['shots'];entries=[];missing=[]
    for n in range(13):
        entry=build_segment(n,lang,shots)
        if entry:entries.append(entry)
        else:missing.append(f'V{n+1:02}')
    if missing:print(lang,'waiting on source clips',missing,flush=True);return
    folder=OUT/lang;concat=folder/'concat.txt';concat.write_text('\n'.join("file '"+(P.parent.parent.parent.parent.parent/entry['video']).as_posix()+"'" for entry in entries)+'\n',encoding='utf-8')
    clean=folder/'picture.mp4'
    run(['ffmpeg','-hide_banner','-v','warning','-y','-f','concat','-safe','0','-i',str(concat),'-map','0:v','-c','copy','-an',str(clean)],V/'render_logs'/lang/'concat.log')
    audio=P/'audio/preview/jinghu_r1'/('' if lang=='zh' else 'en')/'preview.wav';duration=timeline['total'];final=P/'final'/('cr450_jinghu_zh.mp4' if lang=='zh' else 'cr450_jinghu_en.mp4');final.parent.mkdir(exist_ok=True);tmp=final.with_name(final.stem+'.building.mp4')
    ass=(V/'subtitles'/f'{lang}.ass').relative_to(P).as_posix();fontdir=os.path.relpath(REPO/'.cache/fonts/misans',P).replace('\\','/')
    subtitle_sha=sha(P/ass)
    run(['ffmpeg','-hide_banner','-v','warning','-y','-i',str(clean),'-i',str(audio),'-vf',f'ass={ass}:fontsdir={fontdir}','-map','0:v','-map','1:a','-t',str(duration),'-c:v','libx264','-threads','4','-preset','fast','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart',str(tmp)],V/'render_logs'/lang/'final.log');tmp.replace(final)
    info={'version':'subtitle_280_r1','lang':lang,'width':1080,'height':1920,'fps':30,'duration':duration,'video':final.relative_to(REPO).as_posix(),'video_sha256':sha(final),'audio_source':audio.relative_to(REPO).as_posix(),'audio_sha256':sha(audio),'subtitle_files':[(V/'subtitles'/f'{lang}.{ext}').relative_to(REPO).as_posix() for ext in ['srt','ass']],'shots':entries,'transitions':'hard cuts on approved audio shot boundaries; braking and city intervals use continuous source sequence','original_source_audio':'muted; only approved narration used','status':'candidate_not_locked'}
    assert sha(P/ass)==subtitle_sha,'Subtitles changed during render'
    info['subtitle_ass_sha256']=subtitle_sha
    dump(folder/'edit_timeline.json',info);print(lang,'candidate ready',duration,final,flush=True)

if __name__=='__main__':
    ProductionChecklist().gate(P)
    for lang in ['zh','en']:build(lang)
