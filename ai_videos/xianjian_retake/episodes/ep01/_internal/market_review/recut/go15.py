from shoot11 import *
approved_path=ep/'previews/ep02_river_mix/preview.json'
x=read(approved_path)
mix=rd/'mix14'
assert sha(root/x['video'])==x['sha256']==read(mix/'decode.json')['all']['sha']==read(mix/'screen.json')['sha']
assert read(mix/'screen.json')['result']['conclusion'].strip('*').startswith('通过')
assert not read(mix/'browser14.json')['errors']
lf=run11/'listen.json'
if not lf.exists():
 save(lf,dict(approved=True,sheet=sha(approved_path),audio=x['sha256'],time=stamp(),source=rel(approved_path),reply='确认，出片，然后剪辑好整个第二集给我看',authorization=auth,condition='本轮明确确认 03:52 版整集及新增的码头、香兰报急两场听审。02:48.6 问虾一句暂用字幕，正式视频让逍遥开口问。',target=read(run11/'keys.json'),edit=sha(mix/'edit.json')))
if not (run11/'ready.json').exists():
 save(run11/'models15.json',invoke('GET /v1/models',dict(purpose='第二集听审确认后接续五组720p，确认可用性'),lambda:MediaClient().request('GET','/v1/models',timeout=25)))
 assert next(m for m in read(run11/'models15.json')['models']if m['id']=='jimeng_video')['available']
 print('approval and models checked',flush=True)
run([sys.executable,'-u',rd/'shoot11.py','submit'])

