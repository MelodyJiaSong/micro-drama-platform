from pathlib import Path
import sys, json, hashlib, subprocess, re, os, shutil, time
from copy import deepcopy
work=Path(__file__).resolve().parent
ep=work.parents[1]
root=ep.parents[3]
old=ep/'_internal/blocking_v2'
sys.path[:0]=[str(root),str(root/'specs/development/ai_video_management/_internal/eval_suite/cases/pal_ep01_v2'),str(old)]
import contract as ct
from contract import BASE,ASSETS,read,save,short,sha,path_for,frame_key
dest=ep/'previews/ep01_blocking_v3'
ref=ep/'previews/ep01_blocking_v2'
def rel(f):return Path(f).relative_to(root).as_posix()
def keyid(k):return 'ep1_s'+k.replace('.','_st')
def folders():
    return [ep/'filming.json',ep/'prompts.json',ep/'storyboard/storyboard.json',ASSETS/'_internal/continuity.json',ASSETS/'_internal/review_navigation.json']
def run(args):subprocess.run([str(t) for t in args],check=True)
def readframes(f):return [dict(a,key=frame_key(i),until=i['end']) for i in read(f/'audio_preview.json')['items'] for a in i['frames']]

