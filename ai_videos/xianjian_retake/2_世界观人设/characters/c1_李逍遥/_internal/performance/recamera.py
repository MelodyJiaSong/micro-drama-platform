"""Replay our physical input sequence into a fresh process on an untouched copy of the same incoming save."""
from lab import *
from pal import inputs
import traceback
def controls(key):
    src=take(key)
    raw=(src/'inputs.txt').read_text('ascii')
    assert raw.startswith('V1\nR\n?\n') and raw.endswith('Q\n'),raw[:70]
    seq=' '.join(line.replace(' ',',')for line in raw.splitlines()[3:-1])
    assert inputs(seq)==raw
    saved=src/'1.rpg'
    assert sha(saved)==read(src/'capture.json')['save_sha256']
    return str(saved),seq
def again(n,k,dest,occ=0):
    src,seq=controls(k)
    print('re-enter',n,k,dest,flush=True)
    result=replay(n,dest,src,seq,occurrence=occ)
    a=read(take(k)/'capture.json');b=read(result/'capture.json')
    assert a['utc']!=b['utc'] and b['pid'] and a['resources']==b['resources']
    assert b['files']['inputs.txt']==a['files']['inputs.txt']
    return result
if __name__=='__main__':
    for item in sys.argv[1:]:
        n,k,dest=item.split(':')
        try:again(int(n),k,dest)
        except Exception:traceback.print_exc()
