"""Remove two repeated phrases using the actual remote word timings and quiet cuts."""
import json
import hashlib
import numpy as np
import soundfile as sf
from voice_batch import Topic,topic,LineRecords

folder=Topic(topic,'en').lines_dir
cuts={
    'l16':('50d7761478d431bc724676d300330e7564034b1d9b96994aad78957d7de5e125',[(4.465,5.822)],'Remove duplicate step four.'),
    'l20':('936e55f993cb3bb57c262a5de706bd8ebb29769bb25aa6b17c282631bab20d88',[(6.32,6.81),(9.71,10.05),(11.314,12.021)],'Remove duplicate separately and shorten two long pauses.'),
}
records=LineRecords(folder)
for lid,(digest,spans,note) in cuts.items():
    src=folder/f'{lid}_s1.wav'
    original=records.get(src.with_suffix('.json').name)
    assert hashlib.sha256(src.read_bytes()).hexdigest()==digest==original['sha256']
    raw,sr=sf.read(src,dtype='float32')
    assert sr==48000
    start=0
    parts=[]
    fade=round(0.004*sr)
    for a,b in spans:
        end=round(a*sr)
        parts.append(raw[start:end].copy())
        start=round(b*sr)
    parts.append(raw[start:].copy())
    for left,right in zip(parts,parts[1:]):
        assert max(np.max(np.abs(left[-fade:])),np.max(np.abs(right[:fade])))<.03
        left[-fade:]*=np.linspace(1,0,fade)
        right[:fade]*=np.linspace(0,1,fade)
    dst=folder/f'{lid}_s90.wav'
    sf.write(dst,np.concatenate(parts),sr,subtype='PCM_24')
    rec={'type':'edit','text':original['text'],'source_audio':src.name,'source_sha256':digest,
         'source_job_id':original['job_id'],'source_take':1,'removed_seconds':spans,'fade_ms':4,
         'audio':dst.name,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'note':note}
    records.put(dst.with_suffix('.json').name,rec)
    print(lid,rec['sha256'][:12],rec['note'])
