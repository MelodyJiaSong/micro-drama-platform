from see_cast import *
import numpy as np
movies=w/'movies';movies.mkdir(exist_ok=True)
def test(i):
 f=vid(i)
 if not f or not f.exists():return None
 samples=movies/f'{i}.jpg'
 info=json.loads(subprocess.check_output(['ffprobe','-loglevel','error','-show_format','-show_streams','-of','json',f]))
 length=float(info['format']['duration']);v=next(x for x in info['streams'] if x['codec_type']=='video')
 sound=any(x['codec_type']=='audio'for x in info['streams'])
 if not samples.exists() or f.stat().st_mtime>samples.stat().st_mtime:
  ff('-i',f,'-vf',f'fps={6/length},scale=120:180:force_original_aspect_ratio=decrease,pad=120:180:(ow-iw)/2:(oh-ih)/2,tile=6x1','-frames:v',1,'-q:v',2,samples)
 arr=np.asarray(Image.open(samples).convert('L'),dtype='float32')
 z=arr.reshape(arr.shape[0],6,-1)
 change=np.abs(z[:,1:]-z[:,:-1]).mean(axis=(0,2))
 result=dict(path=f.relative_to(root).as_posix(),sha=sha(f),seconds=length,width=v['width'],height=v['height'],audio=sound,change=change.round(2).tolist())
 save(movies/f'{i}.json',result)
 return i
if __name__=='__main__':
 ids=sorted(int(i)for i in read(w/'people.json'))
 with concurrent.futures.ThreadPoolExecutor(4)as pool:valid=[i for i in pool.map(test,ids)if i]
 print(len(valid),valid)
 for j in range(0,len(valid),12):
  group=valid[j:j+12]
  f=movies/f'page{j}.txt'
  f.write_text(''.join("file '"+str(i)+".jpg'\n"for i in group),encoding='utf8')
  ff('-f','concat','-safe',0,'-i',f,'-vf',f'tile=1x{len(group)}:padding=2,scale=500:-1','-frames:v',1,'-q:v',2,movies/f'page{j}.jpg')
