"""只替换自有 JSON 成员的精确字符范围。针对同一文件的并行改动作并发校验。"""
import json,hashlib,os,re,sys,tempfile,uuid,ctypes,msvcrt
from contextlib import contextmanager,ExitStack
from pathlib import Path
from ctypes import wintypes as wt
from copy import deepcopy
from spatial import REPO,HERE,dump
DEC=json.JSONDecoder()
WS=re.compile(r'[\r\n \t]*')
def skip(txt,offset):return WS.match(txt,offset).end()
def digest(a):return hashlib.sha256(a).hexdigest()
def reprsig(a):return digest(json.dumps(a,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode('utf8'))
class Busy(RuntimeError):pass
@contextmanager
def guard(path):
    """Windows 文件共享模式拒绝写入，允许源文件被本事务原子替换。重命名另查文件标识。"""
    fn=ctypes.WinDLL('kernel32',use_last_error=True).CreateFileW
    fn.argtypes=[wt.LPCWSTR,wt.DWORD,wt.DWORD,wt.LPVOID,wt.DWORD,wt.DWORD,wt.HANDLE]
    fn.restype=wt.HANDLE
    h=fn(str(path),0x80000000,1|4,None,3,0x80,None)
    if h in (0,ctypes.c_void_p(-1).value):raise Busy((path,ctypes.get_last_error()))
    fd=msvcrt.open_osfhandle(h,os.O_RDONLY|os.O_BINARY)
    with os.fdopen(fd,'rb')as src:yield src
def swap(f,path):
    """在保留旧文件只读租约的同时，原子改名同卷的私有暂存文件。"""
    api=ctypes.WinDLL('kernel32',use_last_error=True)
    create=api.CreateFileW
    create.argtypes=[wt.LPCWSTR,wt.DWORD,wt.DWORD,wt.LPVOID,wt.DWORD,wt.DWORD,wt.HANDLE]
    create.restype=wt.HANDLE
    setinfo=api.SetFileInformationByHandle
    setinfo.argtypes=[wt.HANDLE,ctypes.c_int,wt.LPVOID,wt.DWORD]
    setinfo.restype=wt.BOOL
    close=api.CloseHandle
    close.argtypes=[wt.HANDLE];close.restype=wt.BOOL
    to=str(path.resolve())
    class RenameEx(ctypes.Structure):
        _fields_=[('flags',wt.DWORD),('root',wt.HANDLE),('bytes',wt.DWORD),('name',wt.WCHAR*(len(to)+2))]
    assert os.path.splitdrive(to)[0]==os.path.splitdrive(str(f))[0] and path.exists()
    r=RenameEx(3,None,len(to.encode('utf-16-le')),to)
    h=create(str(f),0x00010000,1|4,None,3,0x80,None)
    if h in (0,ctypes.c_void_p(-1).value):raise Busy((f,ctypes.get_last_error()))
    try:
        if not setinfo(h,22,ctypes.byref(r),ctypes.sizeof(r)):raise ctypes.WinError(ctypes.get_last_error())
    finally:close(h)
class Sheet:
    def __init__(self,path):
        self.file=path.resolve()
        self.raw=self.file.read_bytes()
        self.src=self.raw.decode('utf-8-sig')
        self.init=json.loads(self.raw)
        self.new=deepcopy(self.init)
        self.bom=b'\xef\xbb\xbf'if self.raw.startswith(b'\xef\xbb\xbf')else b''
        self.nl='\r\n' if '\r\n'in self.src else '\n'
        self.patches=[];self.scope=[]
        self.ready=None
    def encode(self,value,pad):
        return json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False).replace('\n',self.nl+' '*pad)
    def commit_text(self,start,end,replacement,path):
        assert path, '禁止整体覆盖'
        self.patches.append((start,end,replacement))
        self.scope.append({'key':'.'.join(map(str,path)),'before':digest(self.src[start:end].encode('utf8')),'after':digest(replacement.encode('utf8'))})
    def scan(self,initial,proposed,start,end,path,indent):
        if initial==proposed:return
        if type(initial)!=type(proposed)or not isinstance(initial,(list,dict)):
            self.commit_text(start,end,self.encode(proposed,indent),path);return
        keyed=isinstance(initial,dict)
        if (keyed and not set(initial)<=set(proposed))or (not keyed and len(initial)>len(proposed)):
            if not path:raise Busy('禁止更换文件根')
            self.commit_text(start,end,self.encode(proposed,indent),path)
            return
        it=skip(self.src,start+1)
        existing=initial.keys()if keyed else range(len(initial))
        more=[k for k in proposed if k not in initial] if keyed else list(range(len(initial),len(proposed)))
        for ix,name in enumerate(existing):
            if ix:
                assert self.src[it]==',',(self.file,path,it)
                it=skip(self.src,it+1)
            if keyed:
                label,z=DEC.raw_decode(self.src,it)
                assert label==name
                it=skip(self.src,z);assert self.src[it]==':';it=skip(self.src,it+1)
            _,ending=DEC.raw_decode(self.src,it)
            if initial[name]!=proposed[name]:self.scan(initial[name],proposed[name],it,ending,path+(name,),indent+2)
            it=skip(self.src,ending)
        assert it==end-1,(it,end)
        if more:
            at=ending if initial else start+1
            line=self.nl+' '*(indent+2)
            attach=[(json.dumps(n,ensure_ascii=False)+': 'if keyed else '')+self.encode(proposed[n],indent+2)for n in more]
            plus=(','if initial else '')+line+(','+line).join(attach)
            if not initial:plus+=self.nl+' '*indent
            self.commit_text(at,at,plus,path+('+'+str(len(more)),))
    def finish(self):
        if self.ready is not None:return self.ready
        a=skip(self.src,0);z=len(self.src.rstrip())
        self.scan(self.init,self.new,a,z,(),0)
        curs=0;pieces=[];kept=hashlib.sha256()
        for start,end,repl in sorted(self.patches,key=lambda t:t[0]):
            assert curs<=start<=end
            keep=self.src[curs:start];pieces.extend([keep,repl]);curs=end;kept.update(keep.encode('utf8'))
        pieces.append(self.src[curs:]);kept.update(pieces[-1].encode('utf8'))
        self.ready=self.bom+''.join(pieces).encode('utf8')
        assert json.loads(self.ready)==self.new
        self.preserved=kept.hexdigest()
        return self.ready
    def result(self):
        self.finish()
        return {'file':self.file.relative_to(REPO).as_posix(),'base':digest(self.raw),'output':digest(self.ready),'edits':self.scope,'unalteredSha':self.preserved,
            'oldBytes':len(self.raw),'newBytes':len(self.ready),'changed':self.raw!=self.ready}
class Transaction:
    def __init__(self):
        self.batches={}
    def read(self,target):
        if target not in self.batches:self.batches[target]=Sheet(target)
        return self.batches[target]
    def save(self,log,write=False):
        docs=list(self.batches.values())
        history=dict(mode='待写' if write else '仅验算',files=[d.result()for d in docs],completed=[])
        items=[d for d in docs if d.raw!=d.ready]
        if log.exists():raise FileExistsError(log)
        dump(log,history)
        if not write or not items:return history
        # 暂存文件置于同卷、工作组私有目录。所有目标重读并核对后才开始短窗口更新。
        cache=HERE/'_build'/'mutations'/log.stem
        cache.mkdir(parents=True,exist_ok=False)
        files={}
        for idx,d in enumerate(items):
            f=cache/(str(idx)+'.pending')
            with f.open('xb')as dest:
                dest.write(d.ready);dest.flush();os.fsync(dest.fileno())
            files[d]=f
        try:
            with ExitStack()as batch:
                leases={d:batch.enter_context(guard(d.file))for d in items}
                def same(d,stream):
                    if not os.path.samestat(os.fstat(stream.fileno()),d.file.stat()):raise Busy(str(d.file)+' 被替换')
                    stream.seek(0)
                    if stream.read()!=d.raw:raise Busy(str(d.file)+' 发生并发变化')
                for d,stream in leases.items():same(d,stream)
                for d in items:
                    same(d,leases[d])
                    swap(files[d],d.file)
                    if d.file.read_bytes()!=d.ready:raise Busy(str(d.file)+' 替换后发生变化')
                    history['completed'].append(str(d.file.relative_to(REPO).as_posix()))
            history['mode']='变更完成'
        except Exception as ex:
            history['mode']='暂停冲突';history['reason']=str(ex)
            raise
        finally:dump(log,history)
        return history
