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
    rgb=np.asarray(Image.open(picture).convert('RGB'))
    mask=cv2.inRange(rgb,(248,240,227),(255,255,247))
    return sum(int(x[-1]>=500) for x in cv2.connectedComponentsWithStats(mask,connectivity=8)[2][1:])==1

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
