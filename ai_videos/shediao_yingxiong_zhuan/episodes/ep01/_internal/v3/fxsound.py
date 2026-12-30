from track import *
def reference():
 p=R/get(L/'ride/actual.json')[0]['file'];tar=L/'beats';tar.mkdir(exist_ok=True);ref=tar/'鼓点参考.wav'
 if not ref.exists():sp.run(['ffmpeg','-v','error','-i',str(p),'-t','6.4','-c:a','pcm_s16le',str(ref)],check=True)
 asset=tar/'ref.json'
 if not asset.exists():dump(asset,log.invoke('media_generation_service','POST /v1/assets',dict(path=rel(ref),sha256=sha(ref)),lambda:client.upload(ref)))
 return get(asset)['id']
if __name__=='__main__':
 send('beats','按参考音频中开头的低音鼓和弦乐短音的节律，做一条三十秒的真实电影现场拟音。只保留马队在湿的硬泥路上踏过水洼的蹄声和微弱的皮甲摩擦、马匹喷鼻声，从远到近，数匹马交错疾驰，停步，喘息，声像开阔。不要保留任何乐器、音乐、旋律或人声。',opt={'reference_asset_ids':[reference()]})
 for k,prompt in [('ambush','原创器乐，纯打击乐组曲，主题《奔马》。密集急促的十六分音符，持续紧张、庄重、沉郁的中国大鼓和皮鼓，木鱼急敲，低沉定音鼓滚奏，以震撼的低频脉冲和加速轮奏为核心，尾声一拍后戛然而止。全曲只演奏鼓和打击乐，不加旋律，禁用弦乐，禁用笛子，无人声。'),('fraud','原创电影悬疑配乐《暗流》，氛围音乐。持续的极低音弦乐和低音提琴的颤弓，极慢的节奏，稀疏的高音金属泛音和不协和音逐步加压，阴冷诡谲，情绪一直克制。无主旋律，无节拍，无人声，无流行鼓组。'),('ashes','原创器乐电影配乐《余烬》，送别大哥。极度悲怆的低音独奏大提琴和低音弦乐群，由断续哽咽到短促激越再到漫长的留白，五声音阶，慢速，苍茫肃穆，古朴厚重。全曲只有大提琴和低音弦乐，没有任何人声、竹笛、打击乐或流行节拍。')]:
  send(k,prompt,m=music)
