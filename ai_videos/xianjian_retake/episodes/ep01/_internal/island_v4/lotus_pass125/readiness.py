"""Collect measured results on this cut. Never promote a subtitle to a spoken line."""
from core import *
import re, sys
d=read(U/'preview.json'); rows=d['seedance']['groups']
pairs=read(H/'pairs.json')
assert all(x['observations']==[{'before':False,'after':True}]*2 for x in pairs.values())
isolated={}
for dirname in 'd00094dcb5ac44deadca89297766fa1a 6a07bd3e6e7b4027ade4cf4cf3a27172 86bc222637e54dabb8d9ce66951feeda 8f8b3922871643a995f774ac5eb32fe2 ff122ff0fdb140e793a16d917a2342e4 fcdb2793528b407a9448df8b3329b9f7 ec7ec53782e84363abd3998256e2063a'.split():
 z=Path('.audit/eval_suite/isolated')/dirname
 run=read(z/'run.json'); result=read(z/'assessment.json')
 isolated[run['case']]=dict(run=dirname,kind=run['kind'],status=result['status'],score=result['score'],ruleReject=result['dimensions'][0]['evidence'])
failed=[k for k,v in isolated.items()if v['status']!='pass']
br=read(H/'browser.json');assert not br['missed'] and not br['errors'] and br['nav'] and br['groups']==len(rows) and br['pair']==d['pairedPreview']['sha256'] and br['master']==d['sha256']
assert read(H/'served.json')==[f['sha256']for g in rows for f in g['inputs']]
for name in [d['video'],d['pairedPreview']['path']]:
 assert subprocess.check_output(['ffmpeg','-v','error','-i',name,'-map','0:a','-c','copy','-f','hash','-']).decode().strip()==read(H/'check.json')['sameAudio']
transcript='fullmix' if not read(H/'sound.json')['subtitles'] else 'fullbed'
a=read(H/(transcript+'-asr.json'))
assert sha(H/(transcript+'.wav'))==a['source_sha256']
def pcm(src):return subprocess.check_output(['ffmpeg','-v','error','-i',str(src),'-map','0:a','-ar','24000','-ac','1','-f','s16le','-'])
u=pcm(d['video']);v=pcm(H/(transcript+'.wav'))
assert u[:min(len(u),len(v))]==v[:min(len(u),len(v))] and abs(len(u)-len(v))<1500,(len(u),len(v))
letters=lambda s:re.sub('[^一-鿿]','',s).replace('哎呦','哎哟')
audio={}
for item,g in zip(d['items'],rows):
 if not any(x['kind']=='audio'for x in g['inputs']):continue
 line=re.findall('「([^」]+)」',g['shots'][0]['text'])[-1]
 text=''.join(x['text'] for x in a['actual_transcription']['words'] if x.get('type')=='word'and item['t']-.2<=x['start']<item['end']+.28)
 audio[g['id']]=dict(expected=line,heard=text,start=item['t'],end=item['end'],match=letters(line)in letters(text))
miss=[k for k,v in audio.items()if not v['match']]
guards=read(H/'validation.json');assert not guards['prompt']['current']and guards['after']['valid'] and not guards['before']['valid']
state_markers=read(H/'sound.json')['subtitles']
state=dict(manifest=sha(U/'preview.json'),master=d['sha256'],version=d['editVersion'],ruleCases=len(pairs),isolated=isolated,isolatedFailures=failed,scopedPromptControls=len(guards['explicitRules']),mutations=len(guards['prompt']['injected']),castLines=audio,missing=miss,markers=read(H/'sound.json')['subtitles'],visualReview='.audit/adhoc_agents/2026-12-25/lotus125views/match2.txt',readyForFinalReview=not (miss or state_markers or failed))
write(H/'readiness.json',state)
print('scoped',len(pairs),len(rows),len(read(H/'served.json')),'blind failures',failed,'unheard',miss)
if miss or state['markers'] or failed:sys.exit(1)

