from sluice_ready import *
import re
def listed():
 with (ep/'_internal/request_log.md').open('rb')as f:f.seek(-380000,2);t=f.read().decode('utf8','ignore')
 for item in re.findall('~~~json\n(.*?)\n~~~'.replace('~',chr(96)),t.replace('\r',''),re.DOTALL):
  j=json.loads(item)
  if j.get('time','')[0:16]!='2026-12-21T09:24' or j['event']!='request'or j.get('operation')!='multimodal2video':continue
  args=[]
  for a in j['request']['argv'][1:]:
   if a.startswith('--')and '='in a:args+=a.split('=',1)
   elif len(a)<512 and Path(a).is_file():args.append(dict(path=str(Path(a).resolve()),sha256=sha(Path(a))))
   else:args.append(a)
  k=args[args.index('--prompt')+1].splitlines()[0]
  key=str(uuid.uuid5(uuid.NAMESPACE_URL,json.dumps(['transport','dreamina',args,{'timeout':600}],sort_keys=True)))
  yield k,key,j
def check(k,key,j):
 folder=Path('C:/workspace/media_generation_service/.audit/service_requests/provider_calls')/key
 def audit():
  return dict(files=[x.name for x in folder.glob('*')],response=(folder/'response.json').is_file())
 print(k,key,invoke('verify_receipt',dict(original=j['request_id'],id=key,key=k),audit))
if __name__=='__main__':
 for vals in listed():check(*vals)

