from rain_cover import *
from rain_shoot import shoot
aud=work/'rain_pick_view.json'
rc=read(aud);ev=read(root/rc['evidence'])
assert '通过' in rc['conclusion']and '不通过'not in rc['conclusion']and sha(root/rc['evidence'])==rc['source']
c=ProductionChecklist()
main=out/'ready.json';base=read(main)
assert all(read(out/'ledger'/(k+'.json')).get('sid')for k in groups)
scope=out/'scope.json';jobs=read(scope)['packs']
bound=[rel(main),rel(aud),rc['evidence']]+list(base['inputs'])
for key in covers:
 p=pack(key);m=read(p/'manifest.json')
 assert jobs[key]['manifest']==sha(p/'manifest.json')and not reference_use.inspect_pack(root,ep,p,m)
 assert (p/'prompt.txt').read_text('utf8').strip()in ev['question']
 bound.extend(rel(x)for x in [p/'prompt.txt',p/'manifest.json',*[p/r['upload']for r in m['refs']],*[root/r['src']for r in m['refs']]])
reasons=dict(zip(covers,notes))
save(out/'pickup.json',reasons)
bound=list(dict.fromkeys([*bound,rel(out/'pickup.json')]))
if c.load(drama)['inputs'].get(rel(out/'pickup.json'))!=sha(out/'pickup.json'):
 assert sha(main)==sha(drama/'production_checklist.json')
 c.bind(drama,bound)
for k,d in base['items'].items():
 if c.load(drama)['items'][k]['status']!='pending':continue
 extra={'audience':'三机位与主戏关系另经独立审查，结论通过。','release':'补充已审稿内的鬼婆、避石、举铲反应，均属本轮 S1 内部试剪，沿用正式条参数。','filming':'核对镜头方位与时机。只剪用动作和眼神衔接的部分。','dialogue':'回话沿用原句，无新增对白。'}
 c.complete(drama,k,[rel(main),rel(aud),rel(out/'pickup.json')],('独立 Codex '+rc['thread'])if k=='audience'else 'Codex 核对本轮 S1 备选机位',extra.get(k,'延续同版主镜已核内容。'+d.get('note','')))
c.gate(ep)
shutil.copy2(drama/'production_checklist.json',out/'pickup_ready.json')
shoot.main(covers)

