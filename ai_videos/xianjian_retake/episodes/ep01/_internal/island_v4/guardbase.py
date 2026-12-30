from grovebase import *
from tools import scene_board
W=I/'reed5';L=W/'production';L.mkdir(exist_ok=True)
N=ep/'previews/ep03_grove_guard'
S=read(W/'staging.json');M=read(W/'plan.json')
auth5='已在“横剑格挡”6b2303c9d74d四段白模与有声预演之后，用户明确说“好的出片吧”“剪辑好了给我review”。按此版出四段林战，实拍横版720p，剪入已有的登岸、穿林、荷阵画面。'
order=['ep1_s32_g1','ep1_s32_g2','ep1_s33_g1','ep1_s33_g2']
sources=read(loc/'refs.json')
reg=reference_use.policy_for(ep)
if __name__=='__main__':
 print('filming',pp,fi,shot_take.stage_resolution(shot_pack.es.settings(drama).get('prompt',{}),'final'))
 sheet=read(N/'preview.json');assert sha(root/sheet['video'])==sheet['sha256']==read(W/'published.json')['hash']==read(W/'browser.json')['video']
 assert sheet['sha256'].startswith('6b2303c9d74d')
 assert read(I/'listen.json')['approved']
 assert list(M)==list('eafc')
 for k,x in zip(M,S['parts']):assert x['motion']==sha(W/k/'frames.mp4')
 if not (L/'approval.json').exists():
  save(L/'approval.json',dict(authorization=auth5,stage='approved',at=stamp(),resolution='720p',source=rel(N),edition=sheet['sha256'],staging=sha(W/'staging.json'),clips={j:v['motion'] for j,v in zip(order,S['parts'])},fullListen=read(I/'listen.json'),noExtra=True))
 if not(L/'models.json').exists():save(L/'models.json',invoke('GET /v1/models',dict(purpose='第三集横剑版 6b2303c9d74d 720p 正式视频，核对四段动作参考能力'),lambda:MediaClient().request('GET','/v1/models',timeout=33)))
 print([(q['id'],q['available'])for q in read(L/'models.json')['models']if 'video'in q['id']])
 print('before',[(k,len(sc(read(fi),k)['shots']),len(sc(read(pp),k)['groups']))for k in ['s32','s33']])
 print('state',[(k,t['status'])for k,t in [(k,read(loc/'ledger'/(k+'.json')))for k in order]])

