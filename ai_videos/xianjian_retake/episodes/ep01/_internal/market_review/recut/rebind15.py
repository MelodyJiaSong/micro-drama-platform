from status15 import *
from PIL import Image
dest=rd/'r15';dest.mkdir(exist_ok=True)
l=read(run11/'listen.json');assert l['approved'];src=read(pp);old=sha(pp)
failed=[]
for key in keys[:-1]:
 rec=responses()[key]
 log=run11/('recover_'+rec['sid']+'.json');z=read(log)
 assert z['original']==rec and z['state']=='fail' and not z['file'] and 'upload' in z['reason'] or (z['original']==rec and z['state']=='fail' and not z['file'] and 'resource store' in z['reason'])
 p=pack6(key);assert not list((p.parent/'renders').glob('*/generation.json'))and not list((p.parent/'renders/.pending').glob('*.json'))
 m=read(p/'manifest.json')
 for j in m['refs']:
  if j['kind']=='image':Image.open(p/j['upload']).verify()
 failed.append(z)
back6(dest,pp)
for x in src['content']['scenes']:
 if x['id'] not in ('s18','s22'):continue
 for j in x['groups']+x['shots']:
  if j['id'] in [keys[-1],'ep1_s22_st6']:continue
  j['text']=j['text'].replace('红果已收进腰侧素布袋，双手空着，无兵器','腰间只有原有的深色布腰带，双手空着，无兵器')
assert sha(pp)==old;save(pp,src)
for s in src['content']['scenes']:
 if s['id'] in ('s18','s22'):
  for j in s['groups']+s['shots']:
   if j['id'] not in (keys[-1],'ep1_s22_st6'):assert not shot_pack.run(ep,j['id'],True,True)
   assert not shot_pack.run(ep,j['id'],False,True)
for name in ['models.json','models15.json','listen.json']:shutil.copy2(run11/name,dest/name)
save(dest/'timeline.json',{k:v for k,v in read(run11/'timeline.json').items()if k in keys[:-1]})
save(dest/'keys.json',keys[:-1])
save(dest/'recovery.json',dict(at=stamp(),reason='只处理确认失败的上传或存储任务。确认听审的版本已剪掉买果，拍摄稿不保留果袋。对白、角色、服装、镜头时长及场次不变。末镜单独等待原请求。',prior=failed,unchanged=keys[-1]))
s=(rd/'cold11.py').read_text('utf8').replace("g=promptmap()","run11=rd/'r15';cut11=read(rd/'mix14/edit.json')\ng=promptmap()").replace("只据所给图文","最后另接已在拍摄的无对白镜头，少年奔进客栈。只据所给图文")
(rd/'cold15.py').write_text(s,'utf8')
s=(rd/'shoot11.py').read_text('utf8').replace("keys=read(","run11=rd/'r15'\nkeys=read(").replace(",'ep1_s22_g2']","]").replace("run11/'models15.json'","run11/'models15.json',run11/'recovery.json'").replace('17镜合为5组','16镜合为4组').replace('报急五组','报急四组')
(rd/'shoot15.py').write_text(s,'utf8')
print('synced',stamp())

