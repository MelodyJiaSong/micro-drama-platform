"""Two performance scores from the game's 70 Hz playback event log."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
# Each letter names a desk, in player channel order. Rhythm-mode drums are separate.
DESKS = dict(zip("svclfoqbhtpraxmg", "strings viola cello violin flute oboe clarinet bassoon horn trumpet pizz plucked harp short marimba bell".split()))
PARTS = {
 1: ("sloxxcvla","hqsxrcvlo"), 2:("tfsmxrhaa","flsxprqcc"), 3:("tsfhvr","lfqvaa"),
 8: ("floasc","lsqahc"),10:("oqsvhcaam","slqchbaap"),11:("tshhvcqfc","flsvbchqa"),
 12:("sflaqcvhc","flqavchbc"),14:("flqopr","oqaspr"),24:("lfasvcqaa","ofschaqpp"),
 30:("hhbcsclvv","bqccohlsv"),31:("faqorpmvs","loqpramhs"),33:("oqcslhsvv","lhcfbvqaa"),
 34:("oqhaac","lsbrrc"),36:("mofvccqcr","mlshbcrva"),37:("thslor","shfqoa"),
 38:("tssxxr","lhfppa"),39:("tqxphr","sfapqa"),40:("tfschr","lsqvba"),42:("htfcor","qlshfa"),
 45:("fltxar","lqoxga"),47:("oqshvr","lsfcca"),49:("foqhlcmap","lqavfcmpr"),
 50:("flqpac","oqsvar"),51:("oflqxcahp","lsqavcpha"),55:("olavvcfpa","lfpshcoaa"),
 60:("cqahrrvxc","bvhscraqv"),61:("aafg","fqla"),65:("lqpaor","ofaxsc"),70:("hfoqsvhcm","slfovcham"),
 71:("flqorccma","lsoqachmp"),74:("qflsxcahp","tsoavcphx"),75:("alqfscahv","psfoqclva"),
 76:("alqsfcphv","rfolqcavs"),77:("flovhcamr","lsqchvapa"),78:("qsfovcbha","lsfqachvp"),
 82:("sqlfhrcbv","foqlsachv"),86:("lsfoar","fqshpc"),87:("flshacvop","losvpcqah"),
}
DRUMS = ["bass","snare","tom","cym","tamb"]
PERCUSSION = {(31,5):"snare",(49,6):"bass",(49,7):"tom",(49,8):"tamb",
              (36,0):"tamb",(10,8):"triangle",(71,7):"tamb",(77,7):"triangle",(70,8):"tamb"}
LEAD = {1:0, 36:3, 37:2, 42:1, 60:1, 70:1, 74:3, 75:2, 76:1}
BATTLE = {2,3,11,37,38,39,40,42,45,74,86}
TOWN = {14,31,49,50,51,71}
PAN = dict(flute=-.12,clarinet=.17,oboe=.08,violin=-.31,strings=-.43,viola=.15,cello=.39,
           harp=-.54,horn=-.33,trumpet=.36,bassoon=.26,plucked=.32,shortlow=.37,pizz=-.37,short=-.35)


def read_notes(k):
    raw = (HERE/"performance"/f"{k:03}.txt").read_bytes()
    events = [list(map(int,s.split())) for s in raw.splitlines()]
    active, notes = {}, []
    mult, volume, bend = [1]*16,[115]*16,[128]*16
    def finish(c,t):
        if c in active:
            start, pitch, vol, drum = active.pop(c)
            if t > start:
                notes.append((start,t,c,pitch,vol,drum))
    for tick, kind, c, value, flag in events:
        if kind == 13:
            mult[c] = value
        if kind == 11:
            volume[c] = min(value,127)
        if kind == 10:
            bend[c] = value
        if kind != 12:
            continue
        finish(c,tick)
        if value:
            drum = DRUMS[c-6] if flag and c>=6 else PERCUSSION.get((k,c))
            shift = {0:-12, 1:0, 2:12, 3:19, 4:12, 6:0, 14:12}.get(mult[c],0)
            if (k,c) == (31,6) and mult[c]==3:
                drum = "tamb"
            if k in (51,74) and c == 4:
                drum = "bass" if value == 47 else "tamb"
            pitch = value+shift
            if abs(bend[c]-128) > 48:
                pitch += round((bend[c]-128)/128,2)
            if drum:
                pitch = 60
            elif pitch > 100:
                pitch -= 12
            active[c] = (tick, pitch, volume[c], drum)
    for c in list(active):
        finish(c,tick)
    return tick, sorted(notes), hashlib.sha256(raw).hexdigest()


def instrument(name,pitch,duration):
    if name in ("strings","viola","cello","violin"):
        if duration <= 12:
            return "shortlow" if pitch < 57 else "short"
        if pitch < 49:
            return "cello"
        if pitch < 56:
            return "viola"
        return name if name in ("strings","violin") else "strings" if pitch>72 else name
    if name in ("pizz","plucked"):
        return "plucked" if pitch < 56 else "pizz"
    if name in ("oboe","flute","clarinet","bassoon","horn","trumpet"):
        if pitch < 52:
            return "bassoon" if pitch >= 36 else "cello"
        if pitch < 60 and name in ("flute","oboe"):
            return "clarinet"
        if pitch >= 83:
            return "flute"
        if pitch > 72 and name in ("bassoon","horn"):
            return "oboe"
    return name


def arrange(k,version,original):
    ticks, notes, source = read_notes(k)
    free = version == "B"
    lead = LEAD.get(k,0)
    parts = PARTS[k][int(free)]
    score = []
    melody = []
    for i,(a,b,c,p,v,drum) in enumerate(notes):
        if not v:
            continue
        fraction = a/ticks
        front = c == lead and not drum
        if front:
            melody.append([a,b,p])
        name = drum or instrument(DESKS[parts[c]], p, b-a)
        if free and front and .48 <= fraction < .77:
            name = instrument("flute" if k not in BATTLE else "trumpet",p,b-a)
        if drum:
            amp = dict(bass=.38,snare=.22,tom=.18,tamb=.106,triangle=.066,cym=.09)[name]
        else:
            amp = 1 if front else .48 if c == 1 else .49 if p < 53 else .36
            if name in ("harp","pizz","plucked","short","shortlow","marimba"):
                amp *= 1.27
            if p>86:
                amp *= .75
        if free:
            if drum and k not in BATTLE and i%3:
                continue
            if not front and c in (1,7) and fraction<.24 and p>=54:
                amp *= .25
            if not front and not drum and c==5 and b-a>15:
                name = instrument("cello" if k not in TOWN else "plucked",p,b-a)
            amp *= .87+min(.28,fraction*.44)
        gain = max(.001,round(amp*(v/127)**1.7,4))
        pan = round(PAN.get(name,0)+.035*(c%3-1),3)
        score.append([name,a,b,p,gain,pan])
        if free and front:
            if fraction>.32 and b-a>=11:
                below = p-12 if p>65 else p
                support = "horn" if k in BATTLE else "viola" if k not in TOWN else "harp"
                score.append([instrument(support,below,b-a),a,b,below,round(gain*.36,5),.24])
            if k not in BATTLE and b-a>=23 and p<86:
                score.append(["harp",a+2,b,p+12,round(gain*.21,5),-.45])
    assert score
    return dict(track=k,version=version,original=original,performance=source,ticks=ticks,
                melody=hashlib.sha256(json.dumps(melody).encode()).hexdigest(),
                lead_notes=len(melody),notes=score)
