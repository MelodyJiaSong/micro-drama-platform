from ovaltrialpublish import *
sys.path.insert(0,str(R))
from tools.production_checklist import ProductionChecklist
F=U/'open42'
d=rd(U/'selection.json');assert d['revision']=='glade42_r2'
p=E/'EP03-review.md';h=sha(p);md=p.read_text('utf8')
old=rd(F/'before_selection.json')
assert rd(U/'viewcheck.json')['board']==rd(U/'tested.json')['board']==sha(Z/'audio_preview.json')==d['board']
video=rd(T/'video.json');take=rd(T/'release.json');web=rd(T/'webtrial.json')
assert web['sha']==sha(Y/'preview.json')==take['review']
assert video['sha']==take['sha']==sha(R/rd(Y/'preview.json')['video'])
assert rd(T/'trial.json')['board']==sha(F/'before_sheet.json')
assert sha(F/'before_selection.json')==sha(T/'selection.json')or rd(F/'before_selection.json')['board']==rd(T/'selection.json')['board']
assert take['page'] not in md
for k in ['main','motion','refs']:
 assert old[k]in md
 md=md.replace(old[k],d[k])
md=md.replace('5 张候选参考','5 张试拍参考').replace('blender_clay_24s.zip','blender_glade_42s_r2.zip')
md=md.replace('24 秒内有借树、横刀、风咒受击和两次追击。','两段均为 42 秒，可切换林间全景和单人侧拍。第 8 至 9 秒只借树躲一次，余下攻防都放在空地上。可逐帧看横刀、脚底支撑、卸力和抢进的时机。')
md=md.replace('本轮未经出片确认。Blender 视频、此前的白模、旧分镜和已拍林战均不进入候选参考。下方其他版本涉及林战的部分仅存档。','按本次授权试拍一次，只交给模型五张位置图和文字。Blender 动作版单独审看。旧林战保留归档，这次试拍未替换正片。')
marker='## 林战重排 · 本轮审看'
assert marker in md
md=md.replace(marker,marker+'\n\n[五图试拍 · 30 秒原片](http://127.0.0.1:8766'+take['page']+')　·　[本机 MP4]('+str(Path(rd(Y/'preview.json')['video']).relative_to(Path(rel(E)))).replace("\\","/")+')\n\n'+' '.join(rd(T/'watch.json')['checks']))
tmp=p.with_name('EP03-review.md.wide-stage')
shutil.copyfile(p,T/'review_before.md');tmp.write_text(md,'utf8')
assert sha(p)==h;tmp.replace(p)
# Preserve the exact preflight under this trial. Retire only our one-off approval.
c=ProductionChecklist()
result='different active binding, left alone'
if sha(D/'production_checklist.json')==sha(T/'ready.json'):
 shutil.copyfile(D/'production_checklist.md',T/'ready.md')
 c.bind(D,[rel(x)for x in [p,Z/'audio_preview.json',U/'selection.json',T/'trial.json',T/'video.json',Y/'preview.json',T/'watch.json']])
 assert c.load(D)['items']['release']['status']=='pending'
 result='spent; approval frozen in ready.json; fresh submission disabled'
wr(T/'reviewed.json',dict(at=datetime.datetime.now().isoformat(),film=video,review=sha(T/'watch.json'),release=take,web=web,preflight=sha(T/'ready.json'),review_doc=sha(p),binding=result,board=d['board'],raw=True,modelJobs=1,episodeReplaced=False))
print(take['page'],result)
