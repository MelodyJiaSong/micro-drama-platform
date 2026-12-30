from common109 import *
from tools.preview_handoff import check
from tools.service_request import RequestLog
from tools.media_client import MediaClient
from audience109 import review
d=read(src);print(check(d),flush=True)
a=I/'guard109'
assert d['sha256']==read(a/'screening.json')['artifact']==read(a/'played.json')['film']
if not (W/'models.json').exists():
 save(W/'models.json',RequestLog(E).invoke('media_generation_service','models',dict(route='/v1/models',purpose='第三集林战 G10 G11 风咒跃劈 720p 实拍版'),lambda:MediaClient().request('GET','/v1/models',timeout=32)))
print([c['id']for c in read(W/'models.json')['models'] if c['available'] and 'video' in c['id']])
gs=d['seedance']['groups'][-2:]
for g in gs:
 k=g['id'];p=W/k;p.mkdir(exist_ok=True)
 assert not (p/'sent.json').exists()
 save(p/'manifest.json',g)
plan=W/'plan.json'
save(plan,dict(groups=gs,model='seedance2.5',resolution='720p',ratio='16:9',reviewHash=sha(src),review=rel(src),cut=d['sha256'],lead=d['items'][40:43],items=d['items'][43:]))
save(W/'scope.json',dict(directives=['怎么最后一个还是blender动画','我要seedance出的真实片子','同时给我战斗之后剧情的preview吧'],hash=sha(plan),episodeListen=sha(I/'listen.json'),groups=keys,range='仅替换先前交付的风咒和跃劈两组。战后只预览。',maxSubmissionsPerGroup=1))
q='独立冷观众，仅审本次开拍前的图文稿和走位示意。少年渡海求药，救家中长辈。两只小妖已经倒下，大妖亮相，少年刚挡过藤鞭。后两组拍至大妖倒地。看图和下列提示词，分析时空、受力、正面硬挡、喊完才起跳砍中后落地的可读性及连续性，武器、发话人、声音是否冲突。图中风只是预演，视频原件不带特效。不运行工具，不读写其他文件，不声称见过未出成片。第一行明确通过或退回。给1至5分和简短依据。只指出必须开拍前改的问题。\n上一组末镜：'+d['seedance']['groups'][8]['shots'][-1]['text']+'\n'+'\n'.join(g['id']+' '+joined(g)for g in gs)
review('cold',plan,q,[a/'after.jpg',I/'film108/assets.jpg'])
