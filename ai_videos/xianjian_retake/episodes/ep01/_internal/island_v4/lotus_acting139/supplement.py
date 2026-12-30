from inventory import *
sys.path.insert(0,str(Path.cwd()))
from tools.visual_usage import VisualUsage
# Only locally made cuts, inspection frames and their copies. No work directories in use.
reg=e/'_internal/reference_use.json'
z=read(reg)
pre=z['allowed']
assert not set(pre).intersection(z['review'])
items=[];paths=[]
for number in range(135,140):
 root=i/f'lotus_acting{number}'
 assert root.exists() and root.resolve().parent==i.resolve()
 for a in sorted(root.rglob('*')):
  if not a.is_file() or a.suffix.lower()not in ('.jpg','.png','.jpeg','.mp4','.mov','.mkv','.webp')or {'work','reports'}.intersection(a.parts):continue
  assert a.resolve().is_relative_to(root.resolve())
  items.append(dict(path=a.as_posix(),referenceUse='preview-only'))
  paths.append(a)
v=VisualUsage(Path.cwd(),(p/'ep03_lotus_take139/preview.json').resolve(),dict(images=items,seedance=dict(groups=[])))
assert len(v.files)==len(items)
missing=[n for n,r in v.files.items()if r['sha256']not in z['review']]
assert not any(v.files[n]['sha256'] in pre for n in missing)
print('paths',len(paths),'unrecorded',len(missing),'digests',len(set(v.files[n]['sha256']for n in missing)),flush=True)
added=v.register_previews();updated=read(reg)
assert updated['allowed']==pre and not set(pre).intersection(updated['review'])
assert all(x['sha256'] in updated['review'] and x['referenceUse']=='preview-only'for x in v.files.values())
scope={str(k):dict(files=0,previews=0)for k in range(135,140)}
for n0,a in zip(items,paths):
 k=a.relative_to(i).parts[0][-3:]
 scope[k]['files']+=1
 if n0['path'] in missing:scope[k]['previews']+=1
old=read(u/'supplement.json') if (u/'supplement.json').exists() else dict(files={})
write(u/'supplement.json',dict(files={**old['files'],**{n:{**v.files[n],'purpose':('cut'if v.files[n]['kind']=='video'else'comparison')}for n in missing}},scope=scope,allBlocked=True,approvedUnchanged=True,approvedEntries=len(pre),added=old.get('added',0)+added))
print('added',added,scope)