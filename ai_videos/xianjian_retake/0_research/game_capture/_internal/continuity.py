"""Project selected moments from recorded SDLPAL frames. Never runs the game or changes a receipt."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import struct
import subprocess
from pathlib import Path

BASE=Path(__file__).resolve().parent
DRAMA=BASE.parents[2]
read=lambda p: json.loads(p.read_text(encoding='utf8'))
def sha(path):
    with path.open('rb') as file:
        return hashlib.file_digest(file,'sha256').hexdigest()

def decode(path, requested):
    canvas=bytearray(320*200*4)
    with path.open('rb') as raw:
        seq=0
        while header:=raw.read(40):
            ms,*_,index,n=struct.unpack('<10I',header)
            if index!=seq or n>128001: raise ValueError('帧号或长度异常')
            data=raw.read(n*4)
            if len(data)!=n*4:raise ValueError('原始录制未完成')
            pos=0
            while pos<len(data):
                length,start=struct.unpack_from('<HH',data,pos)
                pos+=4
                end=pos+4*length
                if not length or length+start>64000 or end>len(data):raise ValueError('帧增量越界')
                canvas[4*start:4*(start+length)]=data[pos:end]
                pos=end
            if seq in requested:
                yield seq,ms,bytes(canvas)
            seq+=1

def process(scene):
    if not re.fullmatch(r'G\d{3,5}',scene):raise ValueError('游戏场号无效')
    base=BASE/scene
    picked=read(base/'continuity/selection.json')
    batch=picked['batch']
    if not re.fullmatch(r'r\d{2,5}',batch):raise ValueError('无效批次')
    raw=base/batch/'raw/frames.dat'
    meta=read(base/batch/'evidence.json')
    if meta['scope']!=scene or sha(raw)!=meta['recording']['frames.dat']:
        raise ValueError('实录批次或帧数据与证据不符')
    receipt=next(r for r in read(base/'register.json')['receipts'] if r['batch']==batch)
    entries={s['id']:s for s in receipt['manifest']['items']}
    if receipt['manifest']['scene']!=scene:raise ValueError('登记场号不同')
    expected={e for e in entries if entries[e]['category']=='motion'}
    if set(picked['actions'])!=expected:raise ValueError('请逐个填写本批全部动作')
    folder=base/'continuity'/batch
    folder.mkdir(exist_ok=True)
    requested={f for v in picked['actions'].values() for f,_ in v['frames']}
    frames={}
    for index,ms,pixels in decode(raw, requested):
        name=f'f{index:06d}.png'
        path=folder/name
        if not path.exists():
            subprocess.run(['ffmpeg','-v','error','-nostdin','-n','-f','rawvideo','-pixel_format','bgr0',
                '-video_size','320x200','-i','pipe:0','-frames:v','1',str(path)],input=pixels,check=True)
        rgb=subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i',str(path),'-pix_fmt','bgr24','-f','rawvideo','pipe:'])
        if len(rgb)!=320*200*3 or not all(rgb[c::3]==pixels[c::4] for c in (0,1,2)):
            raise ValueError(f'{name} 逐像素核验失败')
        frames[index]=dict(file=name,sha256=sha(path),at_ms=ms,frame=index)
    if set(frames)!=requested:raise ValueError('缺少选定帧')
    groups={}
    for key,row in picked['actions'].items():
        moments=[{**frames[f],'label':label} for f,label in row['frames']]
        lo,hi=entries[key]['at_ms'],entries[key]['end_ms']
        ts=[x['at_ms'] for x in moments]
        # Lead and tail may extend beyond short proxy clips; replay uses the master.
        if not (len(ts)>=3 and ts==sorted(set(ts)) and lo-1500<=ts[0]<hi and lo<ts[-1]<=hi+1500):
            raise ValueError(f'{key} 同步时码不在动作附近')
        groups[key]=dict(note=row['note'],moments=moments)
    result=dict(version=1,batch=batch,actions=groups)
    if trial:=picked.get('adaptation'):
        if not re.fullmatch(r'ep[0-9]{2,5}',trial['episode']) or not re.fullmatch(r'[a-zA-Z0-9_-]{1,64}',trial['preview']):
            raise ValueError('试片目录无效')
        ep=DRAMA/'episodes'/trial['episode']
        refs=read(ep/'_internal/source_map.json')
        preview=read(ep/'previews'/trial['preview']/'audio_preview.json')
        if refs['scene']!=scene or not preview['items']:raise ValueError('试片与游戏场号不匹配')
        canon=json.dumps(read(base/batch/'manifest.json'),ensure_ascii=False,sort_keys=True,separators=(',',':'))
        if hashlib.sha256(canon.encode()).hexdigest()!=refs['digest']:raise ValueError('素材清单版本不符')
        links={}
        for shot in refs['shots']:
            sid=shot['shot']
            if not any(item.get('chapter')==trial['scene'] and item['title'].split(' · ')[0]==sid for item in preview['items']):
                raise ValueError(f'试片中缺少 {sid}')
            for r in shot['references']:
                prefix,key=r['id'].split('/')
                if prefix!=batch or key not in entries or entries[key]['at_ms']!=r['ms']:raise ValueError('素材定位不符')
                links.setdefault(key,[]).append(sid)
        result['adaptation']={**trial,'links':links}
    out=base/'continuity.json'
    text=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
    if not out.is_file() or out.read_text(encoding='utf8')!=text:
        tmp=out.with_suffix('.writing')
        tmp.write_text(text,encoding='utf8')
        tmp.replace(out)
    print(scene,batch,len(groups),'actions',len(frames),'verified frames',len(result.get('adaptation',{}).get('links',{})),'linked sources')

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scene')
    process(parser.parse_args().scene)
