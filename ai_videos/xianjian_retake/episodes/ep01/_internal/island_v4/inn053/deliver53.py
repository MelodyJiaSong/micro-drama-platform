from base53 import *
from zipfile import ZipFile, ZIP_STORED
import urllib.request
view=E/'previews/ep01_inn053';cut=E/'previews/ep01_inn053_cut'
v=read(view/'preview.json');q=read(cut/'preview.json')
assert sha(v['video'])==v['sha256'] and sha(q['video'])==q['sha256']==read(W/'cutproof.json')['sha']
assert sha(P['source']['path'])==read(E/'previews/ep01_threshold_cut/preview.json')['sha256']==P['source']['sha256']
notes=[
'已选。侧坐、微微低头和回望分作两次切入，门环在柱后。','未选。逍遥由院外走来，酒剑仙靠到门扇。','未选。收脚可辨，来向仍反，右侧门环靠近头顶。','圆柱可辨，店巾拿在手中，与原片披肩不同。','仅选开口前的微笑。身体与石座圆柱接触清楚。','重试后成功。右柱与门分离，未替换原对白。','右侧石座可见，坐姿和店巾需连看。','右柱上多出铜环，未选。','柱子与门分离，肩上缺店巾。','下身被地面遮没，未选。','右侧门边与头部重合，支撑物不清。','壶在逍遥手中，地面多出浅色物。','白壶提前出现在酒剑仙身边。','逍遥从门外靠近，白壶已在地上。','递接单镜可读，接原片时托底手跳到壶口，试剪撤回。','原条多出桌面，试剪壶盖和手位不连续，撤回。','还壶时逍遥已站直，与原片蹲姿不接。','倒验空壶清楚，站姿与原片不接。','两人手里各有一把白壶，未选。','壶放在画面左侧，逍遥在门槛另一边。','柱与门可分，原片仍在与逍遥对话的反打中。','壶在左侧，逍遥站姿需与相邻镜头统一。','靠柱明确，柱后仍有通道。','空壶旁多出一块布，逍遥已站起。','两人起身可辨，开头柱和酒剑仙之间留有空隙。','酒剑仙转身向左离画，逍遥站位和视线需与下镜匹配。','逍遥从院里跑来，方向与追出相反。','反打可见楼梯与院门，空壶在画右。']
assert len(notes)==28
files=[];rows=[];total=0
z=view/'EP1-28-takes.zip'
with ZipFile(z,'w',compression=ZIP_STORED)as pack:
 for k,g,x,txt in zip(keys,groups,v['items'],notes):
  d=W/k;f=d/'original.mp4';meta=read(d/'video.json');receipt=read(d/'receipt.json');m=read(d/'measured.json')
  assert sha(f)==meta['sha']==m['sha']and receipt['submit_id']==meta['sid']and joined(g)==receipt['prompt']
  assert m['width']==1280 and m['height']==720 and not m['cuts']and abs(m['frames']-g['seconds']*24)<=2
  assert [z['codec_type']for z in meta['probe']['streams']].count('audio')==1
  name=k+'_'+x['key'];name2=name+'.mp4';pack.write(f,name2)
  pack.writestr('prompts/'+name+'.txt',joined(g).encode())
  sec=x['t'];total+=receipt['credit_count']
  rows.append(f"{sec//60:02d}:{sec%60:02d}   {name}   {g['seconds']}秒   {txt}")
  files.append(dict(file=name2,sha256=meta['sha'],seconds=g['seconds'],frames=m['frames'],credit_field=receipt['credit_count'],status=txt))
 pack.writestr('审看说明.txt',('第 1 集 · 客栈门口补拍原条\r\n\r\n按 B01 至 B28 排列，均为未剪原条，含同期声。时间对应 2 分 11 秒样片连看版。画面为抽帧复看，未做远程逐句转写。整集试剪仅选 B01 两段及 B05 开口前的微笑，保留原声与原交壶戏。\r\n\r\n'+'\r\n'.join(rows)).encode('utf-8-sig'))
 pack.writestr('sha256.txt','\n'.join(f['sha256']+'  '+f['file']for f in files))
with ZipFile(z)as bundle:
 assert bundle.testzip()is None and all(hashlib.sha256(bundle.read(f['file'])).hexdigest()==f['sha256']for f in files)
assert total==2620
urls=[]
for home,page in [(view,v),(cut,q)]:
 url='http://127.0.0.1:8766/episode-preview?path='+rel(home)+'&v='+page['editVersion']
 assert urllib.request.urlopen(url).status==200
 urls.append(url)
for f in [z,Path(q['video']),Path(v['video']),Path(v['video']).parent/'overview.jpg']:
 url='http://127.0.0.1:8766/api/media?path='+rel(f)
 with urllib.request.urlopen(urllib.request.Request(url,headers={'Range':'bytes=0-4095'}))as res:
  assert res.read(4096)==f.open('rb').read(4096)
  print(res.status,rel(f),f.stat().st_size)
 urls.append(url)
save(W/'delivery.json',dict(at=now(),files=files,urls=urls,zip=sha(z),creditsFromSuccessReceipts=total,asr='未做，服务目录无远程 ASR',episode=q['sha256'],raw=v['sha256']))
