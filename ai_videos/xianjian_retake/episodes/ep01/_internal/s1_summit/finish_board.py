from refresh import *
import refresh
import hashlib
def digest(f):return hashlib.sha256(ffcmd('-i',f,'-map','0:a:0','-c:a','copy','-f','adts','-')).hexdigest()
proof=read(stage/'speechcheck.json')
assert proof['audio_sha']==digest(movie)==digest(where/'summit_review_s1/_internal/sound.m4a')
proof2=read(stage/'qc.json')
assert proof2['cut_count']==28 and not any(proof2[k]for k in ['silence','freeze','black'])
refresh.new_audio=lambda info:where/info[1]/'_internal/sound.m4a'
source=read(where/'summit_review_s1/audio_preview.json')
pics=[x for row in source['items']for x in row['frames']]
assert len(pics)==40
def update_affected(item):
 p=next(f for f in pics if Path(f['original']).stem==item['shot'])
 if 19.25<=item['t']<24.416:return still(item)
 assert p['t']==item['t']
 return p
refresh.still=update_affected
prepare()
push()
print('synchronized',proof2['sha'])
