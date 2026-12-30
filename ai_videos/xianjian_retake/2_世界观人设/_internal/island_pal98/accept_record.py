"""把独立审查者已冻结的回执纳入进度。只验原件，绝不代签。"""
from ledger import root,loadfile,report_for,digest,dump,sites,reg
from pathlib import Path
import sys

def retain(names):
    source=root/'review/history_v2.json'
    data=loadfile(source)
    old=digest(source)
    todo=set(names)
    for inst,space,_,cards in sites():
        default='kits/v2/'+inst+'_'+reg['environments'][cards[0]]['area']+'.json'
        for entry in data[inst+'/'+space]:
            key=entry.get('name')
            if key not in todo:continue
            kit=root/entry.get('kit',default)
            result=report_for(inst,space,loadfile(kit),key)
            audit=loadfile(root/'review'/key/'audit.json')
            assert audit['thread'] and len(audit['thread'])>=20
            for r in audit['inputs']:
                assert digest(Path(r['path']))==r['sha256'],r['path']
            assert entry.get('receipt',result['hash'])==result['hash']
            entry['receipt']=result['hash']
            entry.setdefault('kit',kit.relative_to(root).as_posix())
            entry.setdefault('kitSha',digest(kit))
            assert entry['kitSha']==digest(kit)
            print(key,inst,space,result['thread'],[i for i,(s,_)in enumerate(result['rows'],1)if s=='通过'],flush=True)
            todo.remove(key)
    if todo:raise ValueError(todo)
    assert old==digest(source)
    dump(source,data)
if __name__=='__main__':
    retain(sys.argv[1:])
