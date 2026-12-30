"""一次只服务一位实机审查人。使用原生 Codex 标准流传递 localImage，保留每轮公开收发回执。"""
from pathlib import Path
import atexit,sys,time,queue,threading,subprocess,json,hashlib
from uuid import UUID

def load(p):return json.loads(p.read_bytes())
def write(p,d):
 with p.open('x',encoding='utf8')as f:json.dump(d,f,ensure_ascii=False,indent=2)
def hx(data):return hashlib.sha256(data).hexdigest()
def one(data):return json.dumps(data,separators=(',',':'),ensure_ascii=False)
def log(f,method,params):
 f.write(one(dict(method=method,params=params))+'\n');f.flush()
def verify(here,root):
 req=load(here/'request.json')
 assert req['runtime']=='codex'and req['transport']=='codex-stdio'
 sent=load(here/'submission.json');params=sent['params'];sid=params['threadId']
 assert UUID(sid).int and sent['method']=='turn/start'and sid==req['session']
 assert req['thread']==sid or (here.name=='0' and req['thread']is None)
 assert params['input']==[{'type':'text','text':(here/'prompt.md').read_text('utf8')}]+[{'type':'localImage','path':str((root/img['path']).resolve())}for img in req['images']]
 rows=[json.loads(s)for s in (here/'events.jsonl').read_text('utf8').splitlines()]
 assert rows and rows[0]['method']=='turn/started' and rows[-1]['method']=='turn/completed',here
 assert all(r['params']['threadId']==sid for r in rows)
 turn=rows[0]['params']['turn']['id']
 assert rows[-1]['params']['turn']['id']==turn and rows[-1]['params']['turn']['status']=='completed'
 start=load(here/'session.json')
 assert start['thread']==sid and start['sandbox']['type']=='readOnly' and start['start']==('thread/start'if here.name=='0'else start['start'])
 assert not any(r['method']=='unrequestedTool' for r in rows)
 ack=load(here/'acknowledgment.json')
 assert turn==ack['turn']and ack['request']==hx((here/'submission.json').read_bytes())
 msgs=[row['params']['item']['text'].strip()for row in rows if row['method']=='item/completed' and row['params']['turnId']==turn and row['params']['item']['type']=='agentMessage']
 assert msgs and msgs[-1],here
 return sid,msgs

class Channel:
 def __init__(self,exe,cwd,review,prior=None):
  self.folder=review;self.counter=0;self.pending=[];self.events=queue.Queue()
  self.argv=[exe,'--no-daemon','app-server','--stdio']
  self.err=(review/'transport-stderr.txt').open('ab')
  self.proc=subprocess.Popen(self.argv,cwd=cwd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.err)
  atexit.register(self.close)
  def read():
   try:
    for line in self.proc.stdout:
     record=json.loads(line)
     if record.get('method')in ('turn/started','turn/completed','item/completed','error')or 'id'in record:
      self.events.put(record)
   except Exception as exc:self.events.put(('read error',str(exc)))
   finally:self.events.put(('eof',self.proc.poll()))
  threading.Thread(target=read,daemon=True).start()
  self.rpc('initialize',dict(clientInfo={'name':'inn_environment_inspection','version':'1.0'}),150)
  self.notify(dict(method='initialized'))
  self.command='thread/resume' if prior else 'thread/start'
  opts=dict(cwd=str(cwd),approvalPolicy='untrusted',sandbox='read-only')
  if prior:opts.update(threadId=prior,excludeTurns=True)
  else:
   available=self.rpc('model/list',{},160)['data']
   choices=[item['model'] for item in available if item.get('isDefault') and not item.get('hidden')]
   assert len(choices)==1,'Codex 默认审查配置不可用'
   opts.update(model=choices[0],developerInstructions='独立环境验收。只看本次分批送达的资料，按说明自行操作原始游戏和 Blender。所有输入由专门接口执行。不要使用 shell、浏览器、文件、搜索、其他工具或代理。')
  response=self.rpc(self.command,opts,180)
  self.thread=response['thread']['id']
  assert not prior or self.thread==prior
  assert UUID(self.thread).int and response['sandbox']['type']=='readOnly',response['sandbox']['type']
  assert Path(response['cwd']).resolve()==Path(cwd).resolve()
  self.session=dict(command=self.argv,thread=self.thread,start=self.command,model=response['model'],provider=response['modelProvider'],sandbox=response['sandbox'],approval=response['approvalPolicy'])
 def close(self):
  if not self.proc.stdin.closed:self.proc.stdin.close()
  try:self.proc.wait(timeout=25)
  except subprocess.TimeoutExpired:
   self.proc.terminate();self.proc.wait(timeout=15)
  if not self.err.closed:self.err.close()
 def notify(self,body):
  self.proc.stdin.write((one(body)+'\n').encode('utf8'));self.proc.stdin.flush()
 def take(self,limit):
  while time.monotonic()<limit:
   msg=self.events.get(timeout=max(.1,limit-time.monotonic()))
   if not isinstance(msg,dict):raise RuntimeError(msg)
   if 'method'in msg and 'id'in msg:
    self.notify(dict(id=msg['id'],error={'code':-32601,'message':'Environment review accepts no tool or permission requests.'}))
    raise RuntimeError('独立审查试图调用未授权工具 '+msg['method'])
   return msg
  raise TimeoutError('等待原生回执超时')
 def rpc(self,method,params,timeout,here=None):
  self.counter+=1
  request=dict(id=self.counter,method=method,params=params)
  if here:write(here/'submission.json',request)
  self.notify(request)
  until=time.monotonic()+timeout
  while True:
   item=self.take(until)
   if item.get('id')==self.counter:
    if 'error'in item:raise RuntimeError(method,str(item['error'])[:240])
    return item['result']
   if method=='turn/start':self.pending.append(item)
 def turn(self,here,rec,prompt,imgs,root):
  assert rec['thread']==self.thread or (here.name=='0'and rec['thread']is None)
  write(here/'request.json',dict(rec,transport='codex-stdio',command=self.argv,session=self.thread,effort='high'))
  write(here/'session.json',self.session)
  attached=[dict(type='localImage',path=str(q.resolve())) for q in imgs]
  payload=dict(threadId=self.thread,effort='high',input=[dict(type='text',text=prompt),*attached])
  receipt=self.rpc('turn/start',payload,180,here)
  tid=receipt['turn']['id']
  write(here/'acknowledgment.json',dict(turn=tid,request=hx((here/'submission.json').read_bytes())))
  until=time.monotonic()+2300
  with (here/'events.jsonl').open('x',encoding='utf8')as f:
   while True:
    message=self.pending.pop(0)if self.pending else self.take(until)
    method=message.get('method');obj=message.get('params',{})
    if obj.get('threadId')!=self.thread:continue
    if method in ('turn/started','turn/completed'):
     t=obj['turn']
     if t['id']!=tid:continue
     log(f,method,dict(threadId=self.thread,turn={'id':tid,'status':t['status']}))
     if method=='turn/completed':
      if t['status']!='completed':raise RuntimeError(str(t.get('error'))[:184])
      break
    if method=='error' and obj.get('turnId')==tid:
     err=obj.get('error',{})
     log(f,method,dict(threadId=self.thread,turnId=tid,willRetry=obj.get('willRetry'),message=str(err.get('message',''))[:218]))
    if method!='item/completed'or obj.get('turnId')!=tid:continue
    item=obj['item'];typ=item['type']
    if typ=='agentMessage':log(f,method,dict(threadId=self.thread,turnId=tid,item={k:item[k]for k in ('type','text','id')}))
    elif typ=='userMessage':
     fields=[]
     for q in item['content']:
      fields.append({k:q[k]for k in ('type','path','text')if k in q})
     log(f,method,dict(threadId=self.thread,turnId=tid,item={'type':typ,'id':item['id'],'content':fields}))
    elif typ in ('commandExecution','fileChange','mcpToolCall','dynamicToolCall','collabAgentToolCall','webSearch','imageGeneration'):
     log(f,'unrequestedTool',dict(threadId=self.thread,turnId=tid,item={'type':typ}))
     raise RuntimeError('指令外工具 '+typ)
  sid,agent=verify(here,root)
  assert sid==self.thread
  (here/'output.md').write_text(agent[-1]+'\n','utf8')
  return agent[-1]

