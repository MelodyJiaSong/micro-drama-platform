from pathlib import Path
import subprocess as sp,sys,json
w=Path(__file__).parent
dest=w.parents[1]/'previews/block_dream_v3'
dest.mkdir(parents=True,exist_ok=True)
def ff(*argv):
 sp.run(['ffmpeg','-y','-hide_banner','-v','error','-nostdin',*map(str,argv)],check=True)
if __name__=='__main__':
 for name,start,n in [('A',0,468),('B',468,359)]:
  if len(sys.argv)>1 and name not in sys.argv:continue
  ff('-framerate',24,'-start_number',start,'-i',w/'frames/s%04d.jpg','-frames:v',n,'-vf','scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf',15,'-g',24,'-threads',6,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-an','-movflags','+faststart',dest/(name+'.mp4'))
  print('encoded',name,flush=True)
 (w/'join.txt').write_text(''.join("file '"+(dest/f'{x}.mp4').resolve().as_posix()+"'\n" for x in 'AB'),'utf8')
 # Preserve the original game track. Move the laugh, the swings, the falling rock and the sword hit to the new blocking.
 af=('[1:a]aresample=48000,asplit=5[q1][q2][q3][q4][q5];'
     '[q1]atrim=0:8.36,asetpts=PTS-STARTPTS[p1];'
     '[q2]atrim=10.81:13.75,asetpts=PTS-STARTPTS[p2];'
     '[q3]atrim=5.2:7.85,asetpts=PTS-STARTPTS[p3];'
     '[q4]atrim=13.63:30.98,asetpts=PTS-STARTPTS[p4];'
     '[q5]atrim=30.76:34.46,asetpts=PTS-STARTPTS[p5];'
     '[p1][p2]acrossfade=d=0.19[a1];[a1][p3]acrossfade=d=0.145[a2];[a2][p4]acrossfade=d=0.10[a3];[a3][p5]acrossfade=d=0.075,volume=-2.4dB,afade=t=out:st=34.09:d=0.36,asetpts=PTS-STARTPTS[a]')
 ff('-f','concat','-safe',0,'-i',w/'join.txt','-i','Pal98/3.AVI','-filter_complex',af,'-map','0:v','-map','[a]','-c:v','copy','-c:a','aac','-b:a','160k','-ar',48000,'-t','34.458333','-movflags','+faststart',dest/'joined.mp4')
 print(dest)

