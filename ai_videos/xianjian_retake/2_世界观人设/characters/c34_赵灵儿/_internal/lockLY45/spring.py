from extra import *
first=read(spring/'preview.json')
whole=read(master/'preview.json')
blocks=[[8,13,15,17]]+[list(range(i,i+4)) for i in range(32,60,4)]
def gen(j):
 k='m%02d'%j
 g=w/'layout'/(k+'.png')
 fs=[]
 for idx in blocks[j]:
  x=first['items'][idx];f=w/'special'/f'src{idx:02}.png'
  if not f.exists():ff('-ss',(x['t']+x['end'])/2,'-i',first['video'],'-frames:v','1',f)
  fs.append(f)
 grid(fs,g)
 s=prompt+'''\n原有画面底部如有字幕或汉字，全部去掉，补全为原背景，不要加字。'''
 if j==0:s='''第二张是面部表演特写，照原来四格构图只拍五官和眉眼，画面下缘用虚焦前景叶子遮挡，完全不要出现颈下和身体、衣服。不要改变发型，不加衣服或饰物，注意眼神变化与嘴型差别。输出为横向16:9画面，2行2列严格等分四格，不加边框，去掉所有字幕，每格都保持第二张原来的眼部视线和特写景别。只将四格里的同一位成年女子五官改为第一张中的同一位成年女子LY45，精确还原正侧脸、眼型眼距、鼻翼、唇峰和下巴。'''
 make(k,s,[src,g])
if __name__=='__main__':
 save(w/'special.json',dict(frames=blocks,source=first['sha256'],master=whole['sha256']))
 with cf.ThreadPoolExecutor(2)as pool:list(pool.map(gen,range(8)))
