from cut import *
video=cache/'s1_v4.mp4'
before=cache/'reviewed.mp4'
assert sha(video)==read(cache/'audience.json')['sha'] or before.exists()
if not before.exists():shutil.copy2(video,before)
assert sha(before)==read(cache/'audience.json')['sha']
out=cache/'tagged.mp4'
ff('-i',before,'-map','0','-c','copy','-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',out)
print(probe(out)[0].get('color_primaries'),sha(out))
assert probe(out)[0].get('color_primaries')=='bt709'
out.replace(video)

