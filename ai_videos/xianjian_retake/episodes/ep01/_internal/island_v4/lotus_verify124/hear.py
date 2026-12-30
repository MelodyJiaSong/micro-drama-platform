from voice import *
import subprocess
tag=sys.argv[1]
dest=H/(tag+'-asr.json')
if tag=='orig':
 f=H/'before.wav'
 subprocess.run(['ffmpeg','-v','error','-y','-ss','57','-i',str(E/'previews/ep03_lotus_space116/_internal/mix.m4a'),'-t','16.6','-ar','24000','-ac','1',str(f)],check=True)
elif tag in ('pickup','shrine','performance-take'):f=next(x for x in (H/tag).iterdir() if x.suffix in ('.mp3','.wav','.m4a'))
else:f=H/(tag+'.wav')
args=['transcribe','--audio',str(f),'--out',str(dest),'--authorization','第三集荷叶水阵复核停锤和阵心段配音与入点。']
p=H/(tag+'-request-asr.json')
if not (p.exists()or dest.exists()):
 q=dict(argv=args,source=RequestLog.file(f),target=dest.as_posix())
 save(tag+'-request-asr',q)
 log('creation transcribe',q,lambda:c.provider_cli('creation',args))
if dest.exists():print(str(read(dest))[:443])

