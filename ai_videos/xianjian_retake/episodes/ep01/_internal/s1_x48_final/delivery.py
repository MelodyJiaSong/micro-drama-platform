from shoot import *
def examine():
 raw=(ep/'_internal/request_log.md').read_text('utf8')
 raw=raw[raw.rfind('## ',0,raw.rfind('S1 X48')):]if 'S1 X48'in raw else raw[-500000:]
 objs=[json.loads(z)for z in re.findall(r'\x60\x60\x60json\s*\n(.*?)\n\x60\x60\x60',raw,re.S)]
 idx={v['request_id']:v for v in objs if v['event']=='result'}
 for k in sys.argv[1:]:
  pending=read(ledger(k));assert pending['status']=='check' and not pending.get('sid')
  sent=(pack(k)/'prompt.txt').read_text('utf8').strip()
  matches=[v for v in objs if v['event']=='request' and v['operation']=='multimodal2video'and any(str(x).endswith(sent)for x in v['request']['argv'])]
  assert matches,k
  for match in matches:
   result=idx[match['request_id']]['response']
   assert not result['stdout'].strip() and result['returncode']!=0 and 'do request: Get ' in result['stderr']and 'dreamina_cli_user_info' in result['stderr'] and 'deadline exceeded'in result['stderr'],k
  print(k,len(matches),'account preflight timeout before generation',flush=True)
  evidence=work/'refused'/(k+'_'+matches[-1]['request_id']+'.json')
  save(evidence,dict(requests=[m['request_id'] for m in matches],status=pending,stop='读取用户信息的 GET 请求在上传前失败。未进入生成请求，未获任务 ID。'))
  ledger(k).replace(evidence.with_suffix('.prior.json'))
if __name__=='__main__':
 examine()
 os.environ['MEDIA_GENERATION_ATTEMPT']=str(uuid.uuid5(uuid.NAMESPACE_URL,rel(work)+'/retry-preflight-v1/'+'-'.join(sys.argv[1:])))
 main(sys.argv[1:])

