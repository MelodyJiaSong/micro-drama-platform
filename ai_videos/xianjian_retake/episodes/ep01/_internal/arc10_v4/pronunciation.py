from mix import *
from tools.media_audio import run_manifest
base=ep/'audio/preview/yu_hang_voice/s38'
req=read(next(base.rglob('s38_02-request.json')))['request']
out=w/'diction';out.mkdir(exist_ok=True)
def readback():
 spec=out/'manifest.json'
 save(spec,dict(generation=dict(model=jm,options=req['options']),items=[dict(id='g038',text='严格匹配参考青年本人的声音和年龄，年轻人第一次看见石碑，惊喜而好奇，轻声念出地名。只读这四个字，用普通话咬字清晰，第一个字读仙人的仙，xian，平声。纯净对白，只念「仙灵洞天？」')]))
 run_manifest(spec,['g038'])
 res=transcribe(out/'g038_s1.wav','diction38')
 print(res['text'])
def locate():
 from scipy.signal import correlate
 orig=pcm(next(base.rglob('s38_02.wav')))
 path=root/read(w/'layout3.json')['audio']
 a=pcm(path,True)
 ref=a[336*S:341*S].mean(axis=1)
 idx=correlate(ref,orig,mode='valid').argmax()
 v=ref[idx:idx+len(orig)]
 print(len(orig)/S,336+idx/S,np.corrcoef(v,orig)[0,1],np.dot(v,orig)/np.dot(orig,orig))
if __name__=='__main__':readback();locate()
