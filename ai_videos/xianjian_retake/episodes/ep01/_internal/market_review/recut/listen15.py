from common_s import *
from difflib import SequenceMatcher
out=Path(__file__).resolve().parent/'final15';f=out/'all.mp4';ed=read(out/'edit.json');assert sha(f)==read(out/'verified_all.json')['sha']
tag='ep02_words_'+sha(f)[:11];source=out/(tag+'.mp3');target=out/(tag+'.json');ticket=out/(tag+'_request.json')
if not ticket.exists():
 run(['ffmpeg','-v','error','-y','-i',f,'-vn','-ar','16000','-ac','1','-b:a','64k',source])
 args=['transcribe','--audio',str(source),'--out',str(target),'--authorization','用户确认第二集整集出片后剪辑交付，校对包括码头和报急在内的完整成片。']
 save(ticket,dict(sha=sha(f),input=sha(source),at=stamp()))
 invoke('creation transcribe',dict(argv=args,original=rel(f),source=RequestLog.file(source),target=rel(target)),lambda:MediaClient().provider_cli('creation',args))
data=read(target);assert data['http_status']==200 and sha(source)==data['source_sha256']==read(ticket)['input']
def norm(s):return re.sub('[^一-龥]','',s.replace('25','二十五').replace('12','十二').replace('200','二百').replace('8','八'))
asr=data['actual_transcription']
rep={};chunks=[]
for z in ed['chapters']:
 t=z['t'];chunks.append((z['id'],t))
for (name,start),(_,end)in zip(chunks,chunks[1:]+[('end',ed['frames']/24)]):
 t=norm(''.join(z['text']for z in ed['cues']if start<=z['a']<end));s=norm(''.join(z['text']for z in asr['words']if start<=(z['start']+z['end'])*.5<end))
 c=SequenceMatcher(None,t,s,autojunk=False);issues=[(t[i:j],s[a:y])for flag,i,j,a,y in c.get_opcodes()if flag!='equal']
 rep[name]=dict(ratio=c.ratio(),expected=t,heard=s,changes=issues)
 print(name,round(c.ratio(),3),str(issues)[:165])
save(out/'listening.json',dict(episode=sha(f),response=rel(target),checks=rep))
