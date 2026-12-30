"""入口新母片为 hd19。只读已核准的源回执。"""
from entry_plates import *
from pathlib import Path
import hashlib,json
if __name__=='__main__':
    from lenses import owner
    d=Path(__file__).resolve().parent
    follow=json.loads((d/'reconciliation/follow_8d5911023c714598b29c9de7da2c6716.json').read_bytes())
    src=file('mazestart','front',19)
    assert 'result' in follow['stage'] and hashlib.sha256(src.read_bytes()).hexdigest()==follow['file']
    for v in sys.argv[1:]:
        assert v in ('reverse','side','wide','plan')
        shoot('mazestart',v,19,coast+views[v],[src])
