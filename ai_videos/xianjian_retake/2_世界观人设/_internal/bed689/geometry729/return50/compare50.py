from pathlib import Path
import sys,json,hashlib,math,collections
W=Path(__file__).resolve().parent;B=W.parent.parent;G=W.parent/'return46';T=B/'m50';M=B/'m46'
def J(f):return json.loads(f.read_bytes())
def save(n,d):(W/n).write_text(json.dumps(d,ensure_ascii=False,indent=1),'utf8')
def sha(f):
 with f.open('rb')as fp:return hashlib.file_digest(fp,'sha256').hexdigest()
def doc(f):return dict(path=f.resolve().relative_to(Path.cwd()).as_posix(),sha256=sha(f))
template=(G/'compare46.py').read_text('utf8').split('from source46 import *')[1].split("if __name__")[0]
template=template.replace('m46','m50').replace('m43','m46').replace('_delta46','_delta50').replace('_optics46','_optics50').replace('_road46','_road50').replace('(-16.7,16.9),(-30,7.5),(-.45,13)','(-16.7,22.6),(-44,7.5),(-.65,13)').replace("'kitchen':[(-15.32,-5.93),(-12.15,-1.85),(-.17,3.38)]","'kitchen':[(-15.32,-5.93),(-12.15,-.956),(-.17,3.38)],'kitchenWest':[(-14.32,-12.611),(-9.418,-.916),(-.023,2.685)]").replace("print('CAMS',k,len(per),min([v['body'][0],v['camera']]for v in per),issues,","print('CAMS',k,len(per),min([v['body'][0],v['camera']]for v in per),list(issues),").replace("if n!='sections'","if n not in ('sections','walk','turn')")
exec(compile(template,str(G/'compare46.py'),'exec'))
def verify46():
 z=G/'evidence.json'
 assert sha(z)=='fdd470469865a63c3fe55bfc3ebb969f4ca2c3b0cdd4973121a9bc95fcb7b4c9'
 meta=J(z);v=J(G/'verdict.json')
 assert len(v['tables'])==13 and all(r[t]=='通过'for r in v['tables'].values()for t in ['2','6'])
 ev=[r for r in meta['files'] if r['path'].startswith((G.relative_to(Path.cwd()).as_posix()+'/',M.relative_to(Path.cwd()).as_posix()+'/')) and Path(r['path']).suffix in ('.json','.py','.blend') and 'game/'not in r['path']]
 stale=[t for t in ev if not Path(t['path']).is_file()or sha(Path(t['path']))!=t['sha256']]
 print('M46 frozen',len(ev),'mismatch',str(stale)[:360])
 oldkeys={'m46/'+k+'_689.blend'for k in ['yuhang','yuhang_after']}
 for n in oldkeys:assert v['sources'][n.split('/')[1].split('_689')[0]]['project']==sha(B/n)
 save('prior.json',dict(manifest=doc(z),verdict=doc(G/'verdict.json'),report=doc(G/'independent.md'),bound=ev,stale=stale))
def confirm(k):
 j=J(W/f'm50_{k}_base.json')
 assert j['count']==J(T/(k+'_daylight.json'))['objects'] and j['scale']==1 and j['scene']==k
 assert all(sha(T/Path(p).name)==digest for p,digest in j['links'])
 issues=[(room,n,rec)for room,anchors in j['anchors'].items() for n,rec in anchors.items()if rec[1] is None or rec[2]>.002]
 print(k,'anchors',sum(map(len,j['anchors'].values())),'issues',issues)
 for n in ('cross','cameras','routes','facilities'):
  f=W/f'm50_{k}_{n}.json'
  if f.exists():
   r=J(f)
   assert r['host']==sha(W/'read50.py') and r['project']==j['project'] and r['layout']==j['layout']
   assert r['program']==sha(W/({'cross':'risers','cameras':'cameratest'}.get(n,n)+'.py'))
def summary(k):
 c=J(W/f'm50_{k}_cross.json');cams=J(W/f'm50_{k}_cameras.json')
 off=J(W/f'{k}_optics50.json')
 out={}
 for axis,r in c['entries'].items():
  out[axis]=dict(w=r['width'],h=r['head'],p=[(t['contact'],t['missing'])for t in r['poses']])
 s=c['stairs']
 out['stairs']=dict(count=len(s),across=min(t['left'][0]+t['right'][0]for t in s),clear=min(q['ceiling'][0]for q in s),footMiss=[i for i,a in enumerate(s)if any(x[0]is None or abs(x[0]-a['pos'][2])>.004 for x in a['shoes'])],stand=[(i,p['contact'],p['missing'])for i,a in enumerate(s) for p in a['poses'] if p['contact']or p['missing']],landing={k:sum(bool(p['contact']or p['missing']) for p in arr) for k,arr in c['landing'].items()})
 out['anchorError']=max(r[2]for t in J(W/f'm50_{k}_base.json')['anchors'].values()for r in t.values())
 out['rig']=off['rig']
 out['corridors']={n:dict(total=len(x),minHeight=min((r['ceiling'][0]for r in x)),unsupported=[v['xyz']for v in x if v['floor'][0]is None])for n,x in c['section'].items()}
 out['auxBad']={n+'/'+view:dict(cam=o['camera'],gap=o['body'],cut=o['underHalf'])for n,b in cams['extra'].items() for view,o in b.items()if o and o['type']=='PERSP' and (o['body'][0]<.16 or o['underHalf'])}
 print('STAIRS',out['stairs'])
 print('extra',out['auxBad'])
 print('critical',off['invalid'])
 save(k+'_summary50.json',out)
def facilities(k):
 d=J(W/f'm50_{k}_facilities.json')
 def issues(p):return bool(p['contact']or p['missing'])
 result=dict(trees=d['trees'],pots=d['pots'],fixture={n:[v['range'],len(v['bad']),v['faces']['contact'],v['faces']['missing']]for n,v in d['fixtures'].items()},carry={n:[t['contact']for t in a]for n,a in d['carry'].items()},walking={},detour={},lens={})
 for n,a in d['walking'].items():
  result['walking'][n]=dict(total=len(a),collisions=[[r['body']['base'],r['body']['contact'],r['body']['missing']]for r in a if issues(r['body'])],minWidth=min([r['nearest'],r['body']['base']]for r in a),clear=min([.4+r['upper'][0],r['upper'][1]]for r in a))
 for n,a in d['detour'].items():
  poses=[p for v in a['rows']for p in v['poses']];tt=a['turns']
  result['detour'][n]=dict(total=len(poses),turns=len(tt),issues=sum(map(issues,poses)),badTurns=sum(map(issues,tt)),nearest=min([q[1],q[2],v['xy']]for v in a['rows'] for q in v['camera']),maxFoot=max((abs(p['feet'][0][1]-p['feet'][1][1])for p in poses if all(p['feet'])),default=None),minHead=min(v['head'][0]+.34 for v in a['rows']))
 for n,a in d['lens'].items():
  result['lens'][n]=[a['nearest'],a['underHalf'],a['underOne'],a['body']]
 print('trees',d['trees']['clashes'][:4],{t:[j['woodInBox'],j['leavesInBox']] for t,j in d['trees'].items()if t.startswith('街后香樟')})
 print('pot reach',[(n,o['handle'],o['free'],o['closest']['dist']if o['free']else None)for n,o in d['pots'].items()])
 print('fixtures',result['fixture'],result['carry'])
 print('paths',[(n,v['total'],len(v['collisions']),v['minWidth'],v['clear'])for n,v in result['walking'].items()])
 print('detour',result['detour'])
 print('lens',result['lens'])
 save(k+'_facilityReview50.json',result)
if __name__=='__main__':
 if 'prior'in sys.argv:verify46()
 for k in ('yuhang','yuhang_after'):
  for func,suffix in [(confirm,'base'),(delta,'mesh'),(optics,'cameras'),(summary,'cameras'),(routes,'routes'),(facilities,'facilities')]:
   path=W/f'm50_{k}_{suffix}.json'
   if path.exists():func(k)


