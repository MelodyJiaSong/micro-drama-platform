from scout import *
W=I/'island_release'
ptr=rd(W/'dispatch.json')
d=rd(R/ptr['path'])
assert sha(R/ptr['path'])==ptr['source']
sys.path.insert(0,str(I.parent/'s1_summit'))
import viewer
viewer.directory=R/d['work']
viewer.work=W
brief=d['question']+'\n判定请以通过或不通过开头，给出证据和理由。450字内。不调用工具，不读写文件，不声称看过视频或听过音频。'
viewer.ask('cold_'+d['hash'],brief,[R/p for p in d['refs']])
