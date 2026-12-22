"""Write editable orchestral parts, no audio synthesis. MIDI type 1, 480 PPQ."""
from bisect import bisect_right
from collections import defaultdict
from struct import pack
from songs import DIR,read

def variable(n):
    v=[n & 127]
    while n>127:
        n >>= 7
        v.append(128|(n & 127))
    return bytes(reversed(v))

def chunk(name,data):
    return name+pack(">I",len(data))+data

def midi_track(events):
    pos=0
    data=bytearray()
    for t,priority,msg in sorted(events):
        data.extend(variable(t-pos)+msg)
        pos=t
    return chunk(b'MTrk',data+bytes([0,255,47,0]))

def meta(tag,value):
    return bytes([255,tag])+variable(len(value))+value

def export(folder):
    score=read(folder/'score.json')
    beat=[41]*4+[36]*8+[35]*8+[37]*8+[41]*4+[36]*8+[40,43,45,52]
    starts=[0]
    for b in beat:starts.append(starts[-1]+b*4)
    assert starts[-1]==score["ticks"]
    def ppq(t):
        bar=min(len(beat)-1,bisect_right(starts,t)-1)
        return bar*1920+round(480*(t-starts[bar])/beat[bar])
    ctl=[(0,0,meta(3,b'Homeward - Yu Hang')),(0,1,meta(88,bytes([4,2,24,8]))),(0,2,meta(89,bytes([255,1])))]
    for i,b in enumerate(beat):
        if i==0 or b!=beat[i-1]:
            ctl.append((i*1920,3,meta(81,round(1000000*b/70).to_bytes(3,"big"))))
    for bar,title in zip([0,4,12,20,28,32,40],["Water Moon 024","Inn 031","Lotus 077","Homeward","Cello 024","Tutti","Coda"]):
        ctl.append((bar*1920,4,meta(6,title.encode())))
    parts=[("Violins",48,"vs vn"),("Violas",41,"as va"),("Cellos",42,"cs ce"),("Basses",43,"bs"),
           ("Pizzicato upper",45,"vp ap"),("Pizzicato lower",45,"cb cp"),("Flute",73,"fs fl"),
           ("Oboe",68,"os ob"),("Clarinet",71,"cls cl"),("Percussion",0,"bass sn tri tamb cy"),
           ("Bassoon",70,"bn"),("Horns",60,"hn"),("Harp",46,"hp"),("Glockenspiel",9,"gl"),("Timpani",47,"tim")]
    kit={"bass":36,"sn":38,"tri":81,"tamb":54,"cy":49}
    tracks=[midi_track(ctl)]
    for channel,(name,patch,instr) in enumerate(parts):
        events=[(0,0,meta(3,name.encode()))]
        if channel!=9:events.append((0,1,bytes([192+channel,patch])))
        rows=defaultdict(list)
        for k,t,u,p,v,pan in score["notes"]:
            if k in instr.split(): rows[kit.get(k,p)].append((ppq(t),ppq(u),round(97*v)))
        for p,ns in rows.items():
            for i,(t,u,v) in enumerate(ns):
                if i+1<len(ns):u=min(u,ns[i+1][0])
                if u<=t:continue
                events.extend([(t,3,bytes([144+channel,p,min(127,max(1,v))])),(u,2,bytes([128+channel,p,0]))])
        tracks.append(midi_track(events))
    out=folder/"homeward.mid"
    out.write_bytes(chunk(b'MThd',pack(">HHH",1,len(tracks),480))+b''.join(tracks))
    return out

