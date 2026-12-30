from groveprep import *
dest=preview/'_internal'/rev/'submitted'
def prepare():
 setup=read(loc/'scope.json');linked=read(loc/'affected.json')
 actual={};records={}
 for c in ('preview','audio_preview'):
  orig=preview/(c+'.json')
  backup=prior/('review_'+c+'.json')
  if not backup.exists():
   assert sha(orig)==read(loc/'grant.json')['bind'][rel(orig)];shutil.copy2(orig,backup)
 for k,g in doc.items():
  r=read(loc/'ledger'/(k+'.json'));assert r.get('sid')
  rec=shot_take.pending_file(ep,k,r['sid'],'final')
  if not rec.is_file():rec=next(t for t in (pack6(k).parent/'renders').glob('*/generation.json')if read(t)['submit_id']==r['sid'])
  manifest=read(pack6(k)/'manifest.json')
  assert manifest['prompt_sha256']==r['prompt']==setup['packs'][k]['prompt'] and sha(pack6(k)/'manifest.json')==setup['packs'][k]['manifest']
  receipt=read(rec)
  if 'manifest'in receipt:assert receipt['manifest']['prompt_sha256']==r['prompt']
  else:assert receipt['prompt_sha256']==r['prompt']
  directory=dest/k;directory.mkdir(parents=True,exist_ok=True);slides=[];frozen=[]
  for a,b,t in zip(g['assets'],manifest['refs'],setup['packs'][k]['uploads'],strict=True):
   src=pack6(k)/b['upload'];assert sha(src)==t
   if b['kind']=='audio':continue
   assert b['kind']=='image'and t==linked['uploads'][b['key']]
   out=directory/src.name
   if not out.exists():shutil.copy2(src,out)
   assert sha(out)==t
   label=book['assets'][a]['label']
   slides.append(dict(path=rel(out),tag=b['tag'],name=label,role=label+' · '+('环境与空间' if b['key'].startswith('bg')else'造型与比例')))
   frozen.append(dict(asset=a,upload=rel(out),sha=t,tag=b['tag']))
  actual[k]=dict(key=k,kind='main',label='本组已上传',images=slides)
  records[k]=dict(assets=frozen,shots=g['frames'],submitted=r['sid'],prompt=r['prompt'])
 assert len(records)==13
 save(dest/'manifest.json',dict(stage='sent',review=rev,submitted=True,packs=records))
 for c in ('preview','audio_preview'):
  x=read(prior/('review_'+c+'.json'))
  for t in x['items']:
   k=linked['mapping'][t['id']]['group'];t['referencePacks']=[actual[k]]
  x['notes'][-1]=dict(title='本次实拍参考',items=['切换到「模型参考」可看当前镜组实际上传的图片。78 格按连续动作合成 13 组，同组共用参考。','人物原画、实体道具和独立空景用于定造型与空间。真人表演分镜、白模和旧片没有上传。风咒由模型演绎。','荷池段只保留一张方形堤头图，避免出现直达对岸的长桥。预览里的“快到了”和心声暂为字幕，告别有配音。'])
  save(loc/(c+'_sent.json'),x)
 print('submitted',len(records),'groups',sum(len(x['shots']) for x in records.values()),'frames',len({t['sha']for v in records.values()for t in v['assets']}),'images')
def publish():
 for c in ('preview','audio_preview'):
  dst=preview/(c+'.json');new=loc/(c+'_sent.json')
  if sha(dst)==sha(new):continue
  assert sha(dst)==read(loc/'grant.json')['bind'][rel(dst)]
  tmp=dst.with_suffix('.sent.tmp');shutil.copy2(new,tmp);tmp.replace(dst)
if __name__=='__main__':
 prepare()
 if 'publish'in sys.argv:publish()
