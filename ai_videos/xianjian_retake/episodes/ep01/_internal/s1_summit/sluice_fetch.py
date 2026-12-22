from sluice_assets import *
def fetch(f,refs):
 if f.exists():return
 def ident(x):return dict(path=str(x.resolve()),sha256=sha(x))
 args=['--out',{'__cli_output__':str(f.resolve())}]+[q for x in refs for q in ('--ref',ident(x))]+['--prompt-file',ident(f.with_suffix('.txt'))]
 req=str(uuid.uuid5(uuid.NAMESPACE_URL,json.dumps(['codex_image','cli',args,{}],sort_keys=True)))
 url='/v1/provider-recovery/'+req
 try:
  x=invoke('recover_existing',dict(path=url,files=[f.name]),lambda:MediaClient().request('POST',url,json={'files':[f.name]},timeout=15))
  save(delta/(f.stem+'_receipt.json'),x);print(f.stem,str(x)[:380])
 except Exception as err:print(f.stem,str(err)[:185])
for f,refs in [(pin,[room]),(woman,[s33,ghost]),(ravine,[river])]:fetch(f,refs)

