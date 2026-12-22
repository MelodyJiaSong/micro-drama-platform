from paldata import *
from concurrent.futures import ThreadPoolExecutor
import wave
from scipy.io import wavfile
def master(array,path,rate):
    a=array.astype('float32')
    pk=np.max(np.abs(a))
    if pk==0:print('SILENT',path.name,flush=True)
    elif pk>0:a*=float(min(29500.0/pk,9.0))
    wavfile.write(path,rate,a.clip(-32767,32767).astype('int16'))
    return [round(len(a)/rate,3),rate,1 if a.ndim==1 else a.shape[1],round(20*math.log10(max(.0000001,float(np.max(np.abs(a)))/32768)),1)]
def music(mode):
    outputs=[]
    mus=mkf('mus')
    wavs=mkdir(B/('RIX演奏_WAV' if mode=='rix' else 'MIDI演奏_WAV'))
    tmp=mkdir(here/'wavtmp')
    def render(i):
        rix=mkdir(B/'RIX原曲')/f'{i:03}.rix'
        mid=mkdir(B/'MIDI原曲')/f'{i:03}.mid'
        if not rix.exists():rix.write_bytes(mus[i])
        if not mid.exists():shutil.copyfile(game/'Musics'/mid.name,mid)
        dst=wavs/f'{i:03}.wav'
        if mode=='rix':
            p=tmp/f'{i}.raw'
            subprocess.run([here/'rixout.exe',str(i),str(p)],cwd=here,check=True)
            m=master(np.fromfile(p,dtype='<i2'),dst,44100);p.unlink()
        else:
            p=tmp/f'{i}.wav'
            fluid=next((here/'fluid').rglob('fluidsynth.exe'))
            cp=subprocess.run([fluid,'-ni','-q','-g','0.45','-r','44100','-F',p,'-T','wav','-O','float',here/'GeneralUser-GS.sf2',mid],capture_output=True,timeout=120)
            if cp.returncode!=0:print(i,cp.stderr,flush=True); raise RuntimeError(i)
            rate,y=wavfile.read(p)
            m=master((y*32768).astype('float32'),dst,rate);p.unlink()
        return [f'{i:03}',*m,rel(dst),sha(mid),sha(rix)]
    with ThreadPoolExecutor(4) as ex:
        for row in ex.map(render,[i for i,d in enumerate(mus) if d]):
            if len(outputs)%10==0:print(row[:5],flush=True)
            outputs.append(row)
    table(B/(mode.upper()+'曲目.csv'),'曲号 秒 采样率 声道 峰值dBFS 音频文件 MIDI校验SHA256 RIX校验SHA256',outputs)
def sound():
    out=mkdir(B/'游戏音效_WAV')
    rows=[]
    for i,d in enumerate(mkf('sounds')):
        if d:
            p=out/f'{i:03}.wav'
            p.write_bytes(d)
            with wave.open(str(p)) as w:rows.append([i,round(w.getnframes()/w.getframerate(),4),w.getframerate(),w.getnchannels(),8*w.getsampwidth(),rel(p),sha(p)])
    print('sound',len(rows))
    table(B/'音效.csv','编号 秒 采样率 声道 位深 文件 SHA256',rows)
def films():
    def movie(i):
        src=game/f'{i}.AVI'
        archive=mkdir(C/'原始AVI')/src.name
        shutil.copyfile(src,archive)
        assert sha(archive)==sha(src)
        info=probe(src)
        duration=float(info['format']['duration'])
        vid=next(s for s in info['streams'] if s['codec_type']=='video')
        dst=mkdir(C/'过场MP4')/f'CG{i:02}.mp4'
        wav=mkdir(B/'过场原声_WAV')/f'CG{i:02}.wav'
        ff(['-i',src,'-vf','scale=iw*4:ih*4:flags=neighbor,setsar=1','-c:v','libx264','-crf','13','-preset','fast','-threads','4','-pix_fmt','yuv420p','-c:a','aac','-b:a','160k','-movflags','+faststart',dst,'-vn','-c:a','pcm_s16le',wav])
        ff(['-i',src,'-vf',f'fps=12/{duration},scale=288:180:flags=neighbor,tile=4x3','-frames:v','1','-q:v','2',here/f'cg{i}.jpg'])
        ff(['-i',src,'-vf','fps=2','-threads','2',mkdir(A/'过场选帧'/f'CG{i:02}')/'%05d.png'])
        info2=probe(dst);dd=float(info2['format']['duration'])
        print(i,duration,dd,flush=True)
        return [i,duration,vid['width'],vid['height'],vid['r_frame_rate'],rel(dst),rel(wav),sha(src)]
    with ThreadPoolExecutor(3)as ex:rows=list(ex.map(movie,range(1,7)))
    table(C/'原版影片.csv','编号 秒 宽 高 帧率 视频 音轨 AVI校验SHA256',rows)
if __name__=='__main__':
    for m in sys.argv[1:]:
        if m in ['rix','midi']:music(m)
        elif m=='sound':sound()
        elif m=='films':films()
