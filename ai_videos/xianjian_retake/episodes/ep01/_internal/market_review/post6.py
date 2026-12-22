from edit6 import *
from viewer import ask
from lookback_new import *
f=w6/'threshold.mp4'
clips=[b/(k+'.jpg')for k in ['reviewbed','reviewg1','reviewdining','reviewporch']]
tag='ep1_threshold_edit_'+sha(f)[:10]
ask(tag,'你是唯一独立观众，审成片局部修改后的定时抽帧。四组依次是借床脚辩解随后婶婶回话、客房要饭、伙计带一鸡一壶来倒酒随后退酒、酒客离去门前找人。看片中空间、桌面物品是否有明确的突变，房间与走廊、酒杯、菜碟和院外方向能否读懂。有无影响审看的必改项。不要调用工具，不声称听到音频。请以通过或不通过开头，220字内。',clips)
save(w6/'screen.json',dict(movie=sha(f),result=read(work/(tag+'.json'))))
