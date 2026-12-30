from pack import *
old=read(reg)
checked=read(u/'old_inputs.json')
# Contact sheet old_inputs.jpg. Individual decisions below come from looking at those ten images.
grey=[checked[j-1]for j in (3,4,7,8,9,11,12,13,14,15)]
assert len(set(r['sha256']for r in grey))==10
assert all('本镜位置图'in r['role'] and sha(r['path'])==r['sha256']and r['sha256']not in old['allowed']for r in grey)
def register_local():
 local=[f for f in sorted(u.rglob('*'))if f.is_file() and f.suffix.lower()in ('.mp4','.mkv','.jpg','.webp','.png')and ('work'not in f.parts and 'reports'not in f.parts)]
 # The archive insert exposes one extra production source on the board, for comparison only.
 local.append(Path(R[49]['source']))
 only=dict(video=z['video'],images=[dict(path=x.as_posix(),referenceUse='preview-only')for x in local]+[dict(path=t['path'],referenceUse='preview-only')for t in grey],seedance=dict(groups=[]))
 data=VisualUsage(Path.cwd(),(q/'preview.json').resolve(),only)
 added=data.register_previews()
 policy=read(reg)
 assert policy['allowed']==old['allowed']
 assert all(info['sha256']in policy['review']and info['sha256']not in policy['allowed']for info in data.files.values())
 write(u/'local_use.json',{k:{**v,'purpose':('blocking'if k in [t['path']for t in grey]else 'cut'if v['kind']=='video'else 'board'if '/stills/'in k else 'comparison')}for k,v in data.files.items()})
 return added,policy
added,policy=register_local()
usage=VisualUsage(Path.cwd(),(q/'preview.json').resolve(),z)
declared={};unverified=set();usageCounts=Counter()
for name,r in usage.files.items():
 h=r['sha256']
 if r['referenceUse']=='preview-only':
  assert h in policy['review'];v=r
 elif h in old['allowed']:
  assert len(old['allowed'][h])==1 and h not in policy['review']
  v=dict(**{**r,'referenceUse':'generation-reference','purpose':old['allowed'][h][0]})
 elif h in policy['review']:
  v={**r,'referenceUse':'preview-only','purpose':'blocking'}
 else:
  # An unapproved historical plate is visible only for reviewing this archive.
  # Never infer a production approval from a pre-policy upload. Preserve project-wide asset status.
  v={**r,'referenceUse':'preview-only','purpose':'design','archiveOnly':True}
  unverified.add(h)
 declared[name]=v
 usageCounts[(v['referenceUse'],v['purpose'])]+=1
assert len(declared)==len(usage.files)
z['seedance']['visualUsage']=declared
for g in gs:
 for t0 in g['inputs']:
  if t0['kind']=='audio':continue
  r=declared[t0['path']]
  assert r['sha256']==t0['sha256']
  t0.update(referenceUse=r['referenceUse'],purpose=r['purpose'])
b=copy.deepcopy(z);b.pop('video')
b.update(kind='storyboard',title='第 3 集 · 荷叶水阵 · 有声分镜 138',tagline='与试剪同一音轨 · 历史机位示意仅供对位，禁止用于新出片',audio=aud,sha256=ver['audioSha256'],editVersion=ver['audioSha256'][:12],cues=[])
b['seedance']['cutSha256']=b['sha256']
b['seedance']['visualUsage']={k:v for k,v in declared.items()if v['purpose']not in ('cut','board')}
b['navigation']=[dict(label='回到 138 试剪',href=full[len(base):])]
for group in b['seedance']['groups']:
 for sh in group['shots']:
  t=b['items'][sh['item']-1];tag=sh['staging']['view']
  data=next(k for k in group['inputs']+group.get('space',{}).get('localReferences',[]) if k['tag']==tag)
  assert data['kind']=='image'and data['sha256']in policy['review'] and sha(data['path'])==data['sha256'],(group['id'],tag,data['path'])
  assert b['seedance']['visualUsage'][data['path']]['referenceUse']=='preview-only'
  t.update(image=data['path'],referenceUse='preview-only',badge='历史机位示意 · 仅供回看')
for candidate in (b,z):
 assert all(k['referenceUse']=='preview-only' for k in candidate['items'])
 for group in candidate['seedance']['groups']:assert canonical(group)==Path(group['promptPath']).read_bytes()
write(q/'audio_preview.json',b);write(q/'preview.json',z);write(u/'links.json',links)
report=dict(cut=z['sha256'],audio=b['sha256'],slots=len(rows),prompts=len(gs),archiveInputs=sum(len(g['inputs'])for g in gs),archiveReviewOnly=True,unapprovedHistoricalAssets=len(unverified),usage={k[0]+' '+k[1]:v for k,v in usageCounts.items()},newPreviewDenials=added,manuallyReviewedBlocking=[g['sha256']for g in grey],permissionsUnchanged=old['allowed']==policy['allowed'],authorizedRequests=0,credits=0,shaPreview=sha(q/'preview.json'),shaBoard=sha(q/'audio_preview.json'))
if (u/'delivery.json').exists():
 old_report=read(u/'delivery.json')
 assert old_report['cut']==report['cut']
 report['newPreviewDenials']+=old_report['newPreviewDenials']
write(u/'delivery.json',report)
print(links['full'],links['audio'],report['usage'],len(unverified),added,flush=True)
