from materials import *
audit=Path(sys.argv[1]); h=load(rt/'materials.json'); proof=load(rt/'proof.json')
assert sha(r/'blind.md')=='9f430932cff0e92ef19d26540dd086586dfeced15090a8b2419f7066bd74dd1e'
assert sha(r/'report.md')==sha(audit.parent/'output.md')=='a8e2535d1a5b64c0b3a9cd114bdcd128d4873ca2cb780b8d1d5b91f92e277041'
lines=[(rt/'findings.txt').read_text(encoding='utf-8-sig').strip(),'']
for label,k in [('上轮盲审',sha(r/'blind.md')),('上轮报告',sha(r/'report.md')),('v006 工程包',h['v006']),('v007 工程包',h['v007']),('v007 源文件集合',proof['source']),('v007 复验日志',proof['log']),('proof.json',sha(rt/'proof.json')),('materials.json',sha(rt/'materials.json')),('a624_legs.csv',sha(rt/'a624_legs.csv'))]:lines.append('- '+label+' `'+k+'`')
lines.extend(['','| 动作 | 版本 | 项目 | 摘要 |','|---|---|---|---|'])
for k in 'a611 a615 a616 a619 a621 a622 a624'.split():
 ver=h[k]['version']; assets=h[k]['now'];assert h[k]['matches'] and h[k]['altered']==['actions/'+k+'/'+k+'.md']
 for key,sign in {**assets,**proof[k+'refs']}.items():assert sha(c/key)==sign,key
 for p in [k+'.md','color.mp4','white.mp4','Master.png','white.png','pose.csv']+(['Side.png'] if k=='a622' else []):
  hh=next(val for path,val in assets.items() if path.endswith('/'+p))
  if p.endswith('.mp4'):
   rec=load((rt if ver=='v007' else r)/(k+'_'+p.split('.')[0]+'.played.json'))
   assert rec['sha256']==hh and rec['rate']==1 and rec['ended'] and rec['time']==rec['duration']
  lines.append('| '+k+' | '+ver+' | '+p+' | `'+hh+'` |')
out=('\n'.join(lines)+'\n').encode('utf-8')
result=[rt/'report.md',audit/'output.md'];assert all(not p.exists() for p in result)
for p in result:
 with p.open('xb') as f:f.write(out)
assert sha(result[0])==sha(result[1]);print('FROZEN',sha(result[0]),'size',len(out),'proof',sha(rt/'proof.json'))
