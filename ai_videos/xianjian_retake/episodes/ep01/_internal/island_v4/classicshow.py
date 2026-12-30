from tidepublish import *
from innclassic import H
def publish():
 q=rd(one/'preview.json');r=rd(H/'release.json')
 assert sha(H/'ep01.mp4')==r['sha']==rd(H/'checkep01.json')['sha']
 if r['sha']==q['sha256']:return
 assert r['prior']==q['sha256']==sha(R/q['video'])
 assert r['unchangedVideo'] and r['unchangedSub'] and r['cueRecovered']>.97 and r['inn']['frame']==900
 assert round(q['items'][20]['t']*24)==900
 save(H/'before.json',q)
 q['tagline']='5 分 47 秒 · 720p · 游戏原曲版'
 q['notes'][0]=dict(title='开场配乐',items=['追逐用游戏第 86 轨。剑卡在石壁后，音乐收住，听见婶婶叫逍遥。','00:37.5 李大娘露脸，客栈原曲从头响起。两人说起逍遥的爹娘时，再转到《床脚那片木楔》。',q['notes'][0]['items'][-1]])
 q['links']=[dict(label='游戏原声 · 客栈',path=r['inn']['source']),dict(label='游戏原声 · 追逐选曲',path=r['selection']['track'])]+q.get('links',[])
 assert rd(one/'preview.json')==rd(H/'before.json')
 install(one,H/'ep01.mp4',q)
 print(url(one))
if __name__=='__main__':publish()

