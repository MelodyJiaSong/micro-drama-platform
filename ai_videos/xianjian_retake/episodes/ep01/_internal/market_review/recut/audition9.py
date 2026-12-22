from common_s import *
from difflib import SequenceMatcher
rd=Path(__file__).resolve().parent
f=rd/'episode.mp4'
o=read(rd/'edit.json');record=read(rd/'decode.json');assert sha(f)==record['episode']['sha']
v3=read(ep/'previews/ep02_arc_v3/audio_preview.json')
tag='words_'+sha(f)[:10];source=rd/(tag+'.mp3');target=rd/(tag+'.json');ticket=rd/(tag+'_request.json')
if not ticket.exists():
 run(['ffmpeg','-v','error','-y','-i',f,'-vn','-ar','16000','-ac','1','-b:a','64k',source])
 args=['transcribe','--audio',str(source),'--out',str(target),'--authorization','EP02 审片修订，核对用户要求剪辑的 S7 到 S22 片中对白。']
 save(ticket,dict(sha=sha(f),input=sha(source),at=stamp()))
 invoke('creation transcribe',dict(argv=args,original=rel(f),source=RequestLog.file(source),target=rel(target)),lambda:MediaClient().provider_cli('creation',args))
data=read(target);assert data['http_status']==200 and sha(source)==data['source_sha256']==read(ticket)['input']
def norm(s):return re.sub('[^一-龥]','',s.replace('25','二十五').replace('12','十二').replace('200','二百'))
asr=data['actual_transcription']
rep={}
first=[dict(chapter=z['key'].split('_')[1],t=z['a'],text=z['text'])for z in o['cues']]
second=[dict(z,t=z['t']+o['frames']/24-v3['chapters'][10]['t'])for z in v3['cues']if int(z['chapter'][1:])>=17 and '字幕'not in z['who']]
second+= [dict(z,t=z['t']+o['frames']/24)for z in read(rd/'tail.json')['inserts']if z['voiced']]
second.sort(key=lambda x:x['t'])
for name,start,end,seq in [('S7-16',0,o['frames']/24,first),('S17-22',o['frames']/24,record['episode']['duration'],second)]:
 t=norm(''.join(z['text']for z in seq));s=norm(''.join(z['text']for z in asr['words']if start<=(z['start']+z['end'])*.5<end))
 c=SequenceMatcher(None,t,s,autojunk=False);issues=[(t[i:j],s[a:y])for flag,i,j,a,y in c.get_opcodes()if flag!='equal']
 rep[name]=dict(ratio=c.ratio(),expected=t,heard=s,changes=issues)
 print(name,c.ratio(),str(issues)[:420])
save(rd/'listening.json',dict(episode=sha(f),response=rel(target),checks=rep))
