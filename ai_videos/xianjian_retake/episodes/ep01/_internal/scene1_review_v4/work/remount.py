import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from alt import *
fn=here/'cut.py'
draft=cache/'prior'
draft.mkdir(exist_ok=True)
for f in [fn,cache/'s1_v4.mp4',cache/'audience.json',cache/'edits.txt']:
 if not (draft/f.name).exists():shutil.copy2(f,draft/f.name)
src=replace((draft/'cut.py').read_text(encoding='utf8'))
src=src.replace("34,67,","38,71,").replace("624:352:'600+50*max(0,1-n/10)':'max(0,178-5.55*n)'","672:378:'502+94*max(0,1-n/13)':'max(0,117-4.75*n)'")
src=src.replace("102,123,","106,127,").replace("再顺婶婶的视线找木剑。','eq=","再顺婶婶的视线找木剑。','crop=776:436:252:0,scale=1280:720:flags=lanczos,eq=")
src=src.replace("scale=3072:1728:force_original_aspect_ratio=increase:flags=lanczos,","scale=3072:1728:force_original_aspect_ratio=increase:flags=lanczos:out_color_matrix=bt709,")
src=src.replace("str(item)).encode()","str(item)+'709').encode()").replace("'-c:v','libx264'","'-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264'")
src=src.replace('婶婶的拾剑动作全程在画外。','只留起身，画面不带入画左的拾剑素材。')
fn.write_text(src,encoding='utf8',newline='\n')

