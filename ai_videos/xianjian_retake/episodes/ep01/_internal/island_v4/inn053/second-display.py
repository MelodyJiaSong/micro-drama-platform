from edit import *
import urllib.request
def display():
 proof=read(W/'cutproof.json');h=proof['sha'];tag=h[:12];pr=read(prior)
 assert sha(vout)==h and pr['sha256']==sha(movie)==proof['before']
 dest=O/'_internal'/tag;dest.mkdir(parents=True,exist_ok=True)
 target=dest/'trial.mp4';shutil.copy2(vout,target);assert sha(target)==h
 pr.update(title='第 1 集 · 三更之约 · 酒剑仙试剪',tagline='5 分 47 秒 · 720p · 原片音轨 · 补拍对照，未锁片',video=rel(target),sha256=h,editVersion=tag,version=O.name)
 pr['notes']=[dict(title='这次试剪',items=['保留整集原声、客房段和原有剪辑节奏。03:10 和 03:13 用同一条里的侧坐和回望，交代身体靠柱、门扇在外。','03:37 观察讨酒前的反应。04:59 观察壶从逍遥交到酒剑仙手中。分镜动作和表演仍待确认。']),*pr['notes'][:1]]
 pr['navigation']=[dict(label='补拍样片与实际提示词',href='/episode-preview?path='+rel(O.parent/'ep01_inn053')+'&view=seedance'),dict(label='对照此前正片',href='/episode-preview?path='+rel(prior.parent))]
 edits=[]
 for (lo,hi,k,a),desc in zip(patches,['醉客坐地靠着独立圆柱，腿沿门槛向左伸出。','逍遥笑意收住。醉客听到脚步，回头看他。','逍遥转背，醉客笑着看向他。','两人交接白瓷壶，酒剑仙接稳后抬壶饮酒。','酒剑仙一饮而尽，逍遥想拦已晚。']):
  mid=(lo+hi)//2
  x=next(t for t in pr['items']if t['t']<=mid/24<t['end'])
  img=dest/f'{lo}.jpg'
  n,im=next(frames(vout,mid,mid+1));cv2.imwrite(str(img),im.to_ndarray(format='bgr24'),[1,96])
  x.update(image=rel(img),photoAt=mid/24,detail=desc,note=desc,badge=k+' · 补拍选段')
  edits.append(dict(time=lo/24,group=k,startInSource=a/24,frames=hi-lo,shot=x['shot']))
 assert all(Path(i['image']).exists() for i in pr['items'])
 save(dest/'selection.json',edits)
 save(O/'preview.json',pr)
 print(edits)
 print('http://127.0.0.1:8766/episode-preview?path='+rel(O)+'&v='+tag)
if __name__=='__main__':display()
