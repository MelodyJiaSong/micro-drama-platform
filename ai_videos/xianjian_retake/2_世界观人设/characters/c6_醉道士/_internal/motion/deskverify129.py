"""只确认预览设置补丁的内容和适用范围，保留所有原工程核对记录。"""
from book import *
from zipfile import ZipFile
from pack import U
from edition import SET7,KEEP
import sys,math
base='v008'
rev='v009'
prev=M/'takes/v008_clean'
after=M/'takes/v009_clean'
orig=load(M/'takes/v008/source.json')
src=load(M/'takes/v009/source.json')
zfile=C/src['artifact']
patch={'Assets/Editor/Export.cs','README.md'}
traces=['k6002','k6003','a612']
audit=M/'checks/v009/reopen.json'
def verify():
    assert load(M/'checks/v008/edit_reopen.json')['state']=='通过'
    assert set(orig['hashes'])==set(src['hashes'])
    assert {k for k,h in orig['hashes'].items()if src['hashes'][k]!=h}==patch
    assert src['archiveSha']==digest(zfile)==digest(M/'takes/v009/download.zip')=='752d8de7ffd35da80018b0c08e1fd7bcb9dfe38299510efb5ca6965273152159'
    assert hashlib.sha256(json.dumps(src['hashes'],sort_keys=True).encode()).hexdigest()==src['sourceFingerprint']
    with ZipFile(zfile)as z:
        assert z.testzip() is None and len(z.namelist())==65
        for name,h in src['hashes'].items():
            assert hashlib.sha256(z.read('C6Motion/'+name)).hexdigest()==h
    log=sorted(after.glob('verify-*.log'))[-1]
    contents=log.read_text(encoding='utf8',errors='replace')
    assert 'C6 FINISH verify' in contents and 'C6 START verify' in contents
    assert not re.search(r'error CS\d+|Shader error|Exception:|Missing script|Aborting batchmode',contents)
    editor=(after/'editor.txt').read_text('utf8').splitlines()
    assert editor[:3]==(prev/'editor.txt').read_text('utf8').splitlines()[:3]
    assert editor[4:]==(prev/'editor.txt').read_text('utf8').splitlines()[4:]
    assert editor[0]=='6000.7.1f1'and editor[2]=='Assets/Scenes/C6.unity'
    records={}
    for k in SET7+KEEP:
        d=after/k;a=prev/k
        assert editor[3]in(d/'verify.ok').read_text(encoding='utf-8-sig')
        assert ('C6 DONE '+k) in contents
        comp=['adjustments.csv','pose.csv','screen.csv','contact.csv','swords.csv','probe.txt']
        if k in traces:comp+=[('edit-trace/'+n)for n in ('pose.csv','screen.csv','contact.csv','swords.csv','restored.json','probe.txt')]
        refs={}
        for n in comp:
            h=digest(d/n)
            assert digest(a/n)==h,(k,n)
            refs[n]=h
        frames=len((d/'pose.csv').read_bytes().splitlines())-1
        assert frames==load(M/'checks/v008/edit_reopen.json')['entries'][k]['frames']
        rec=dict(frames=frames,compared=refs,passed=digest(d/'verify.ok'))
        if k in traces:
            lines=(d/'edit-trace/preview.txt').read_text('utf-8-sig').split()
            assert lines[0]==k and int(lines[1])==(250 if k=='k6003'else int((d/'probe.txt').read_text('utf-8-sig').splitlines()[1].split(',')[0]))
            assert lines[2:]==['0.250000','True','False'if k=='a612'else'True'],lines
            rec['preview']=dict(frame=int(lines[1]),loop=True,playing=lines[4]=='True',rate=.25)
            print(k,lines,flush=True)
        records[k]=rec
    total=sum(d['frames']for d in records.values());assert total==6252
    print('工作版重开通过',len(records),total,flush=True)
    meta=dict(archive=src['archiveSha'],inputs=src['sourceFingerprint'],editor=editor,log=digest(log),
                baseline=digest(M/'checks/v008/edit_reopen.json'),changed=sorted(patch),entries=records,frames=total,state='通过')
    textfile(audit,json.dumps(meta,ensure_ascii=False,indent=2))
    return meta
def apply():
    data=verify()
    for name,sha in orig['hashes'].items():
        assert digest(U/name) in {sha,src['hashes'][name]},name
    with ZipFile(zfile)as z:
        for name in sorted(patch):
            f=U/name
            if digest(f)==src['hashes'][name]:continue
            stage=M/'work'/(f.name+'.v009.patch')
            stage.write_bytes(z.read('C6Motion/'+name))
            assert digest(stage)==src['hashes'][name]and digest(f)==orig['hashes'][name]
            os.replace(stage,f)
    for name,expected in src['hashes'].items():assert digest(U/name)==expected,name
    print('工作工程与下载包源文件一致',len(src['hashes']),digest(audit))
if __name__=='__main__':
    if '--install' in sys.argv:apply()
    else:verify()
