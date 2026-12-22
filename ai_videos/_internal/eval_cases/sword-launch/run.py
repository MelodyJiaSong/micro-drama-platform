"""One frozen test. All inputs and expected outputs are relative to this directory."""
import json,hashlib,re,sys
from pathlib import Path
from PIL import Image
import numpy as np
import cv2
ROOT=Path(__file__).resolve().parent

def read(p):
    return json.loads(p.read_text(encoding='utf8'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def measure(folder):
    d=read(folder/'input.json')
    text=d['text']
    refs=d['refs']
    picture=folder/d['picture']
    frames=d['frames']
    times={f.get('beat'):f['t'] for f in frames}
    parts='影 唤剑 破石 助跑 跃起 踏剑 失衡 站稳 穿云 入洞 撞壁 坠落 紫袖 梦醒'.split()
    return all(k in times for k in parts) and all(times[b]>times[a] for a,b in zip(parts,parts[1:])) and times['影']<=3 and times['站稳']-times['助跑']>=4 and 34<=times['梦醒']<=35

def main():
    integrity=read(ROOT/'manifest.json')
    for path,value in integrity.items():
        p=ROOT/path
        if not p.is_file() or p.is_symlink() or not p.resolve().is_relative_to(ROOT) or sha(p)!=value:
            raise SystemExit('Invalid fixture: '+path)
    results=[bool(measure(ROOT/x)) for x in ('before','after')]
    print(json.dumps({'before':results[0],'after':results[1]},sort_keys=True))
    if results!=[False,True]:
        raise SystemExit('Regression: expected rejection, then acceptance')
if __name__=='__main__': main()
