from assemble7 import *
from cards7 import update
def publish():
 ds=read(cut/'decode.json');seq=read(cut/'edl.json');rec=read(cut/'screen.json');f=cut/'market.mp4'
 assert rec['movie']==ds['sha']==sha(f)
 assert ds['timing']==sha(cut/'edl.json')and rec['result']['conclusion'].strip('*').startswith('通过')
 assert sha(root/rec['result']['evidence'])==rec['result']['source']
 from flash7 import ah
 match=read(cut/'audio_match.json')
 assert match['film']==sha(f)and match['asr']==sha(dat(2)/'final.json')and read(dat(2)/'final.json')['audio']==match['input']==sha(cut/'second/market.mp4')
 assert match['stream']==ah(f)==ah(cut/'second/market.mp4')
 allrows=[read(cash(k))for k in keys]
 assert len(allrows)==len(set(x['sid']for x in allrows))==18
 assert all(x['status']=='stored' and sha(root/x['path'])==x['sha']for x in allrows)
 folder=directory(2);folder.mkdir(exist_ok=True);dst=folder/'ep02_market_cut.mp4'
 if not dst.exists():shutil.copy2(f,dst)
 assert sha(dst)==ds['sha']
 data=dict(title='第 2 集 · 我也会去',lang='zh',duration=seq['frames']/24,tagline='第 2 集 · Seedance 720p · 剪辑审看',items=seq['items'],chapters=seq['chapters'],notes=[dict(title='本集线索',items=['灶间领钱买虾，水井边听到小虎替父求药。','香兰邀婶侄喝粥，秀兰约逍遥晚些再来拿礼物。','河边没买到虾，老杨的一句话让逍遥想起婶婶。']),dict(title='声音与配乐',items=['保留拍摄对白与环境声，井边称呼和腊八粥两句用听审版补音。鱼摊回忆沿用灶间原声。余杭实机原曲与改编配乐交替。'])],links=[dict(label='对照第二集听审版',href='/episode-preview?path='+rel(out('s7-s16'))+'&audio=1')])
 thumbnail(2,data,dst);showmovies([2]);update(2)
 print('published',rel(dst))
def docs():
 for f in [ep/'README.md',drama/'README.md']:
  back6(w7,f)
  orig=f.read_bytes();s=orig.decode('utf8')
  s=s.replace('previews/ep01_gaze_cut)','previews/ep01_threshold_cut)',1).replace('previews/s1_pulse_cut)','previews/s1_threshold_cut)',1)
  link='[第二集 · 我也会去 · 720p 导演审看](http://127.0.0.1:8766/episode-preview?path='+rel(directory(2))+')'
  if link not in s:
   s=s.replace('previews/ep01_threshold_cut)','previews/ep01_threshold_cut)\n\n'+link,1)
  if f==ep/'README.md':
   for k in (3,4,5):
    s=s.replace('previews/ep%02d_'%k+main6(k).replace('-','_')+')','previews/'+target(k,main6(k)).name+'&audio=1)',1)
   s=s.replace('从仙灵岛传闻转到短刀的去处','从仙灵岛传闻转到身世疑云，留意出铺时的佩刀')
   s=s.replace('本页为有声静帧。','表内为有声分镜，可切换故事板和模型参考。').replace('S16、S17、S45、S47 的字幕按回听定时，未取得远程转写结果。正式拍摄授权仍限于第一场。','S45、S47 的字幕按回听定时。第二集已听审，第三至五集为预览。')
  if s.encode('utf8')!=orig:f.write_bytes(s.encode('utf8'))
if __name__=='__main__':
 if 'docs'in sys.argv:docs()
 else:publish()
