"""按机位原地生成替换片段，写回前后验证未分配区段的原始字节。"""
from pathlib import Path
import os,json,hashlib,re,uuid
here=Path(__file__).resolve().parent
history=here/'reconciliation/ledgers'
file=here.parents[2]/'_internal/environment_surveys.json'
initial='12504ad03dd47bf69af9961aaaee4537ff1b62bc1f94fc58e392dde6c0a0ef72'
mounted='f8d4a569a5f41399dc94c2e5cfc176208bf2ffc1922d2331eb54ed16f1b3d38b'
def digest(x):return hashlib.sha256(x).hexdigest()
def commit(registry,changes,old):
    raw=registry.read_bytes()
    assert digest(raw)==old
    archive=history/('environment_surveys_'+old+'.json')
    if not archive.exists():archive.write_bytes(raw)
    assert archive.read_bytes()==raw
    # 首版从备份还原未动区段的原始缩进，其余轮次仅从当前版本计算。
    source=(history/('environment_surveys_'+initial+'.json')).read_bytes()if old==mounted else raw
    assert old!=mounted or digest(source)==initial
    t=source.decode('utf8')
    table=json.loads(source)
    assert table.keys()<=changes.keys()
    ids=set(json.loads((here/'deliveries.json').read_bytes()))
    edits={k for k in changes if changes[k]!=table.get(k)}
    assert all(k.split('/')[0] in ids for k in edits)
    if not edits:return
    nl='\r\n'if '\r\n'in t else '\n'
    def fmt(obj):
        return json.dumps(obj,ensure_ascii=False,indent=2).replace('\n',nl+'  ')
    dec=json.JSONDecoder()
    def spans(s):
        i=s.index('{')+1
        rows={}
        while True:
            i=re.compile(r'\s*').match(s,i).end()
            k,i=dec.raw_decode(s,i)
            i=re.compile(r'\s*:\s*').match(s,i).end()
            v,j=dec.raw_decode(s,i)
            rows[k]=(i,j,s[i:j])
            i=re.compile(r'\s*').match(s,j).end()
            if s[i]=='}':return rows,j
            assert s[i]==','
            i+=1
    rows,end=spans(t)
    append=[fmt(k)+': '+fmt(changes[k])for k in changes if k not in table]
    if append:t=t[:end]+(','+nl+'  ')+(','+nl+'  ').join(append)+t[end:]
    for k in reversed(list(rows)):
        if k not in edits:continue
        i,j,_=rows[k];t=t[:i]+fmt(changes[k])+t[j:]
    def verify(s):
        assert json.loads(s)==changes
        after,_=spans(s)
        assert all(after[k][2]==rows[k][2]for k in table if k not in edits)
    verify(t)
    tmp=registry.with_name('.survey-'+uuid.uuid4().hex+'.tmp')
    tmp.write_bytes(t.encode('utf8'))
    import time
    try:
        for i in range(50):
            assert registry.read_bytes()==raw,'勘景登记有并行修改，停止并重读'
            try:
                os.replace(tmp,registry)
                break
            except PermissionError:
                if i==49:raise
                time.sleep(min(2,.12*(i+1)))
    finally:
        if tmp.is_file() and tmp.read_bytes()==t.encode('utf8'):tmp.unlink()
    verify(registry.read_bytes().decode('utf8'))
    held=registry.with_name('.survey-7bfa92f0797c49c897c03afadab82363.tmp')
    if held.is_file() and held.read_bytes()==registry.read_bytes():held.unlink()
    print('本组变更',len(edits),'原值字节保持',len(table)-len(edits.intersection(table)),flush=True)
if __name__=='__main__':
    x=file.read_bytes()
    if digest(x)==mounted:commit(file,json.loads(x),mounted)
    else:print('现场已变化，未覆盖',digest(x))
