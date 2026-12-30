"""各版均播放同一个剪后音轨。对白、字幕、逐镜安排与声音版绑定。"""
from reelsO import *
from reelsO import gray as fullWhite
def title(k):return P/(k+'_first')
def fp(k):return title(k)/(k+'.mp4')
def pair(k):return title(k)/'pair.mp4'
def gray(k='board'):return title(k)/'white.mp4'
def deliver_audio():
 p=V/'soundtrack_J.m4a';c=E/'cue/_internal/v3'
 b=get(c/'mixJ/binding.json')
 assert sha(p)==b['files'][rel(p)]==get(c/'qc/dub_J/scribe.json')['source_sha256']=='c6602f502f1f9d7582c7f269d3f3d157096fd6352e86a9fc15802ce588127178'
 assert b['voices']==207 and b['sampleCount']==total*2000
 assert b['positions']==sha(c/'studio5/review.json')
 assert sha(V/'dialogueJ.ass')=='b28b1f9c254eabb6d9825ecb6d348f1a61afd55a7fe8ad1d047819ce0bd4595a'
 return p
cue=get(V/'timelineJ.json')
assert all([x[k]for k in ('key','sid','frame','frames','place')]==[y[k]for k in ('key','sid','frame','frames','place')]for x,y in zip(cue,tl,strict=True))
