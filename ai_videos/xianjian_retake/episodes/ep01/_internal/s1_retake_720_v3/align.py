from editing import *
import difflib
story=read(ep/'previews/ep01_blocking_v3_s1/audio_preview.json')
def han(s):return re.sub('[^一-鿿]','',s)
def lines(key):
    sub=story['cues']
    gid=int(key[1:])
    lb,ub={3:(0,2),4:(2,9),5:(9,17),6:(17,27),7:(27,34),8:(34,38)}[gid]
    return [s['text'] for s in sub[lb:ub]]
def wordtime(key):
    tx=read(work/'transcripts'/(key+'.json'))['actual_transcription']
    words=[]
    for w in tx['words']:
        t=han(w['text'])
        if w['type']!='word' or not t:continue
        for j,c in enumerate(t):
            a=w['start'];d=(w['end']-a)/len(t)
            words.append((c,round(a+j*d,3),round(a+(j+1)*d,3)))
    return words
def markers(key,txt=None,verbose=True):
    ww=wordtime(key)
    target=txt or lines(key)
    raw=''.join(w[0] for w in ww);asked=han(''.join(target))
    dm=difflib.SequenceMatcher(a=asked,b=raw,autojunk=False)
    hits={ii+k:jj+k for ii,jj,size in dm.get_matching_blocks() for k in range(size)}
    if verbose:print(key,'ASR',raw)
    cues=[];idx=0
    for label in target:
        length=len(han(label))
        match=[i for i in range(idx,idx+length) if i in hits]
        if match:
            begin=max(0,hits[match[0]]-(match[0]-idx))
            end=min(len(ww)-1,hits[match[-1]]+idx+length-1-match[-1])
            cues.append([ww[begin][1],ww[end][2],label])
        else:cues.append([None,None,label])
        idx+=length
    if verbose:print(' '.join(str(a)+'-'+str(b)+' '+v for a,b,v in cues))
    return cues
if __name__=='__main__':
    for key in sys.argv[1:]:
        try:
            m=read(work/'screen'/(key+'.json'))
            print(key,m['duration'],m['moves'])
            if key not in ['g1','g2','st1']:markers(key)
        except FileNotFoundError:print(key,'waiting')
