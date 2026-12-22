"""《回首是余杭》 4/4，44 小节。以实机三个动机为基础写作的独立器乐主题。"""
from produce import HERE, CLIENT, HttpClient, invoke, read, save, sha, time, uuid, wave
from arrange import read_notes, PANS
from seating import REG

DEST=HERE/"themes"/"overture"
DEST.mkdir(exist_ok=True)
# 70 pulses per second. 4 bars of mist, 8 at the inn, 8 crossing water,
# 8 new refrain, 4 recalled at the threshold, 8 tutti, 4 turn home.
beat=[41]*4+[36]*8+[35]*8+[37]*8+[41]*4+[36]*8+[40,43,45,52]
starts=[0]
for b in beat: starts.append(starts[-1]+b*4)
notes=[]
def put(voice,bar,offset,length,p,level,pan=None):
    t=starts[bar]+round(offset*beat[bar])
    u=t+round(length*beat[bar])
    if voice in REG:
        lo,hi=REG[voice]
        assert lo<=p<=hi,(voice,p,bar)
    assert u<=starts[-1] and u>t and t>=0
    notes.append([voice,t,u,p,round(level,3),PANS[voice] if pan is None else pan])

def line(bar,mel,voice,v,trans=0,gate=.97):
    pos=0
    for pitch,d in mel:
        if pitch:
            s=voice if d>=.7 else {"fs":"fl","os":"ob","vs":"vn","cls":"cl","cs":"ce","as":"va"}.get(voice,voice)
            put(s,bar,pos,d*gate,pitch+trans,v*(1 if pos%1==0 else .84))
        pos+=d
    return pos

def quote(track,bar,shift,long,short,level,top=None):
    total={24:654,31:1171,77:1125}[track]
    bars=4 if track==24 else 8
    for a,b,c,p,vol,d in read_notes(track)[1]:
        if a>=total or c!=0 or d:continue
        pos=round(a*bars*16/total)/4
        dur=round(min(total,b)*bars*16/total)/4-pos
        if dur<=0:continue
        pitch=round(p)+shift
        v=level*(1 if pos%1==0 else .85)
        put(long if dur>=.74 else short,bar,pos,dur*.965,pitch,v)
        if top and dur>=.49:put(top,bar,pos,dur*.84,pitch+12,v*.32)

# Actual bass, open fifth or tenth, inner lines, top of the harp figure.
ch={
'd':(38,45,53,57,62,65),'c':(36,43,52,55,60,64),'b':(34,41,50,53,58,62),
'g':(31,38,46,53,58,62),'a':(33,40,52,57,60,64),'f':(29,36,45,53,60,65),
'e':(40,45,52,57,60,64),'s':(33,40,50,55,57,64),'x':(33,40,49,52,57,64)}
def bed(bar,key,v,style):
    low,fifth,third,mid,high,top=ch[key]
    if style=="dance":
        for i,p in enumerate([low,fifth,low,fifth]):
            put("cb",bar,i,.46,p,.64*v)
            put("cp",bar,i,.49,p+12,.52*v)
            put("ap",bar,i+.5,.33,mid,.45*v)
            put("vp",bar,i+.5,.33,high+12,.42*v)
        put("tamb",bar,1,.3,60,.12*v)
        put("tamb",bar,3,.3,60,.18*v)
        return
    put("bs",bar,0,3.88,low,.55*v)
    put("cs",bar,0,3.86,third,.54*v)
    put("as",bar,0,3.9,mid,.38*v)
    if style in ("water","high"):
        arp=[low+12,fifth+12,third+12,high,top,high,third+12,fifth+12]
        for i,p in enumerate(arp):put("hp",bar,i/2,1.0,p,(.44 if i%2 else .58)*v)
    if style=="high":
        put("hn",bar,0,3.5,high,.43*v)
        put("vs",bar,0,3.8,mid+12,.39*v,.31)
        for t in (0,1.5,2,3):
            put("ce",bar,t,.44,low+12,.67*v)
            put("va",bar,t+.5,.32,mid,.44*v)
        if key in ("d","a","s","x"):
            put("tim",bar,0,1.5,50 if key=="d" else 45,.64*v)
    if style=="quiet":
        for i,p in enumerate([low+12,fifth+12,third+12,high+12]):
            put("hp",bar,.5*i,1.8,p,.40*v)

# D-C-D is the hinge: the same gesture can resolve to a laugh or a lament.
quote(24,0,3,"os","ob",.91)
for i,k in enumerate("dacd"): bed(i,k,.64,"quiet")
line(3,[(0,2),(57,.5),(60,.5),(62,.5),(64,.5)],"cl",.56)
quote(31,4,-11,"cls","cl",.98)
for i,k in enumerate("dagcdagc"):bed(i+4,k,.94,"dance")
for i in (4,8):
    line(i+1,[(0,2.5),(69,.5),(72,.5),(74,.5)],"fl",.67,12)
    line(i+3,[(0,3),(52,.5),(53,.5)],"bn",.66)
for a,b,c,p,v,d in read_notes(31)[1]:
    if a<1171 and c==0:put("vp",4,round(a*128/1171)/4,.24,round(p)-11,.44)
# 077 lotus melody in D. A moving line passes below the broad violin notes.
quote(77,12,2,"vs","vn",1.02)
for i,k in enumerate("dbfcgbad"):
    bed(i+12,k,.67+.045*i,"water")
    if i in (0,2,4,6):
        put("tri",i+12,0,1,60,.18)
line(12,[(50,2),(53,1),(55,1),(58,2),(57,1),(53,1),(57,3),(60,1),(55,2),(52,1),(0,1)],"cs",.64)
line(16,[(55,3),(53,1),(50,2),(53,1),(58,1),(57,2),(52,2),(53,2),(57,1),(0,1)],"hn",.63)
# New singable eight-bar refrain. A held sixth crests over the homecoming.
song=[
[(69,.75),(72,.25),(74,1.5),(72,.5),(69,1)],
[(65,1.5),(67,.5),(69,1.5),(0,.5)],
[(67,.5),(69,.5),(72,1),(74,.5),(76,.5),(77,1)],
[(76,1.5),(74,.5),(72,1),(0,1)],
[(74,.75),(72,.25),(74,1),(77,1.5),(79,.5)],
[(81,2),(79,.5),(77,.5),(74,1)],
[(72,.5),(74,.5),(76,1),(74,.5),(72,.5),(69,1)],
[(74,3),(0,1)]]
for first in [20,32]:
    loud=first==32
    for i,mel in enumerate(song):
        bar=first+i
        bed(bar,"dbfcgbad"[i],1.05 if loud else .8,"high" if loud else "water")
        assert line(bar,mel,"vs" if loud else "fs",1.14)==4
        if loud:
            line(bar,mel,"fs",.60)
            line(bar,mel,"as",.76,-12)
            if i in (0,4,7):
                put("cy",bar,0,.75,60,.24)
                put("bass",bar,0,1,60,.48)
        else:
            line(bar,mel,"as",.46,-12)
        if i in (1,3,7):
            line(bar,[(0,3),(60,.5),(62,.5)],"cl",.52)
    for i in (2,6):
        put("sn",first+i,3,.2,60,.22)
        put("sn",first+i,3.5,.2,60,.17)
        put("sn",first+i,3.75,.2,60,.21)
quote(24,28,-9,"cs","ce",1.17)
for i,k in enumerate("dacd"):bed(i+28,k,.55,"quiet")
line(31,[(0,1.5),(69,.5),(72,.5),(74,.5),(76,.5),(77,.5)],"fs",.68)
# End with the first inn phrase slowed into a question, answered on the lute-like harp.
line(40,[(74,.5),(72,.25),(74,.25),(69,.5),(72,1),(69,.5),(67,.5),(65,.5)],"cl",.85)
line(41,[(67,1),(65,.5),(64,.5),(62,1.5),(0,.5)],"os",.88)
for i,k in enumerate("bcdd"):bed(i+40,k,[.67,.58,.46,.32][i],"quiet")
line(42,[(74,.5),(72,.5),(74,.5),(77,2.5)],"fs",.82)
put("gl",43,0,2,86,.17)
put("hp",43,0,3,74,.63)
put("vs",43,0,3,69,.25)
score=dict(edition="concert-3",ticks=starts[-1],notes=sorted(notes,key=lambda n:n[1]),
           sources={str(k):read_notes(k)[2] for k in (31,24,77)},sections=[round(starts[i]/70,2) for i in (0,4,12,20,28,32,40)])
print(score["sections"],len(notes))
sheet=DEST/"score.json"
save(sheet,score)
rid=str(uuid.uuid5(uuid.NAMESPACE_URL,"xj/return/"+sha(sheet)))
path="/v1/jobs/"+rid
sent=DEST/(rid+".json")
if not sent.exists():
    asset=invoke("POST /v1/assets",dict(path=str(sheet),size=sheet.stat().st_size,sha256=sha(sheet)),lambda: CLIENT.upload(sheet))
    assert asset["sha256"]==sha(sheet)
    body=dict(model="orchestra_score",request_id=rid,prompt="《回首是余杭》独立主题曲，按总谱原速演奏，保留全部休止与尾响。",
              options={"reference_asset_id":asset["id"]}, authorization="用户指定当前 Codex 独立写一首仙剑主题曲，不使用 Suno。")
    save(sent,body)
    job=invoke("POST /v1/jobs",body,lambda:CLIENT.generate(**body))
else:
    job=invoke("GET "+path,{},lambda:CLIENT.request("GET",path))
for _ in range(150):
    if job["state"] not in ("queued","running"):break
    time.sleep(7)
    job=invoke("GET "+path,{},lambda:CLIENT.request("GET",path))
print(job["state"],job.get("error"),job.get("result"))
assert job["state"]=="completed" and job["id"]==rid
url=path+"/artifacts/music.wav"
assert any(a["url"]==url for a in job["artifacts"])
def get():
    with HttpClient(timeout=120) as h:
        r=h.get(CLIENT.url+url,headers=CLIENT.headers)
        r.raise_for_status()
    tmp=DEST/"music.tmp"
    tmp.write_bytes(r.content)
    assert sha(tmp)==job["result"]["sha256"]
    with wave.open(str(tmp),"rb") as f:
        assert f.getnframes()==starts[-1]*630+88200 and f.getnchannels()==2 and f.getsampwidth()==3
    tmp.replace(DEST/"music.wav")
    return dict(file=str(DEST/"music.wav"),**job["result"])
receipt=invoke("GET "+url,dict(target=str(DEST/"music.wav")),get)
save(DEST/"receipt.json",dict(request_id=rid,score=sha(sheet),**receipt))


