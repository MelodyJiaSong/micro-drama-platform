from join9 import *
from scan9 import cv2,sheet
off=v3['chapters'][10]['t']
newlines=[dict(chapter='s18',shot='st1',name='wharf',t=31.875,end=34.458333,who='李逍遥',text='张四哥，今天有鲜虾吗？'),dict(chapter='s19',shot='st1',name='house',t=104.,end=106.458333,who='李逍遥',text='咦，这不是铁臂神鹰吗？')]
spec={i['chapter']+'_'+i['shot']:i for i in v3['items']if i['t']>=off-.001}
def timing(x):return (int(x[0])*3600+int(x[1])*60+int(x[2]))+int(x[3])/1000
def captions():
 lines=[]
 for j in range(17,23):
  t=spec['s%d_st1'%j]['t']-off
  text=(pg/f's{j}_review_v1/_internal/zh.srt').read_text('utf-8-sig')
  for block in re.split('\n\n+',text.strip()):
   n,st,msg=block.split('\n',2);pos=re.findall('[0-9]+',st);a=timing(pos[:4])+t;b=timing(pos[4:])+t
   if j==20 and '老天保佑'in msg:msg='张四　'+msg
   lines.append((a,b,msg))
 for z in newlines:lines.append((z['t']+.07,z['end']-.04,z['text']))
 lines.sort();srt=''.join(str(i+1)+'\n'+tc(a)+' --> '+tc(b)+'\n'+msg+'\n\n' for i,(a,b,msg) in enumerate(lines))
 (rd/'boards.srt').write_text(srt,encoding='utf8')
def main():
 captions()
 sequence=[]
 for key,x in spec.items():
  for u in x['frames']:
   n=round(24*(u['t']-off));sequence.append((n,key,u['image']))
 # Stay with the speaker on the dock until he finishes his wish. A tighter size makes it a match cut.
 series=[]
 for n,key,path in sequence:
  mode=''
  if key=='s20_st3':
   path=spec['s20_st2']['image'];mode='mid'
  series.append((n,key,path,mode))
  if key=='s19_st1':
   series.append((n+14,key,spec['s19_st2']['image'],'close'))
 series.sort()
 assert series[0][0]==0
 last=round(24*back['duration'])
 metadata=[];photos={};pairs=[]
 out=rd/'board_plates';out.mkdir(exist_ok=True)
 for j,(n,key,path,mode)in enumerate(series):
  stop=series[j+1][0]if j<len(series)-1 else last
  im=cv2.imread(str(path));assert im is not None,path
  h,w=im.shape[:2];dw=min(round(h*16/9),w);dh=min(round(w*9/16),h)
  if mode=='mid':dw,dh=int(.72*dw),int(.72*dh)
  if mode=='close':dw,dh=int(.63*dw),int(.63*dh)
  x0=(w-dw)//2 if not mode else round((w-dw)*(.21 if mode=='close'else .34))
  y0=(h-dh)//2 if not mode else round((h-dh)*.08)
  im=cv2.resize(im[y0:y0+dh,x0:x0+dw],(1280,720),interpolation=cv2.INTER_LANCZOS4)
  dst=out/('%03d.png'%j);assert cv2.imwrite(str(dst),im,[cv2.IMWRITE_PNG_COMPRESSION,1])
  photos[j]=cv2.resize(im,(224,126));pairs.append((j,key+' %.2f'%(n/24)))
  metadata.append(dict(at=n,count=stop-n,key=key,src=path,sha=sha(path),mode=mode,plate=rel(dst)))
 assert all(r['count']>0 for r in metadata)
 sheet('v3boards',photos,pairs,6,209)
 save(rd/'boardlist.json',dict(input=sha(pg/'ep02_arc_v3/audio_preview.json'),list=metadata,newlines=newlines))
 txt=rd/'boards.txt';txt.write_text(''.join("file '%s'\noption framerate 24\nduration %.9f\n"%(Path(row['plate']).absolute().as_posix(),row['count']/24)for row in metadata)+"file '%s'\noption framerate 24\n"%Path(metadata[-1]['plate']).absolute().as_posix(),'utf8')
 fil="fps=24,setsar=1,subtitles=boards.srt:force_style='FontName=Microsoft YaHei,FontSize=18,PrimaryColour=&H00FFFFFF,Outline=1.45,Shadow=0,MarginV=16',scale=1280:720:out_color_matrix=bt709,format=yuv420p"
 subprocess.run(['ffmpeg','-v','error','-nostdin','-y','-f','concat','-safe','0','-i',str(txt),'-an','-filter_threads','3','-vf',fil,'-frames:v',str(last),'-c:v','libx264','-crf','14','-preset','veryfast','-threads','6','-g','24','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-video_track_timescale','24000','newback.mp4'],check=True,cwd=rd)
 assert int(probe(rd/'newback.mp4')[0]['nb_frames'])==last
 print(len(metadata),last,flush=True)
 save(rd/'boardrender.json',dict(sha=sha(rd/'newback.mp4'),list=sha(rd/'boardlist.json'),srt=sha(rd/'boards.srt')))
if __name__=='__main__':main()
