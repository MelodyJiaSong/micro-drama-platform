from zipfile import ZipFile, ZIP_STORED
from fetch_songs import *
from arrange import read_notes
from adapt import REF,AD

hooks={"op1":[44,45],"op2":[86,72],"ed1":[79,80],"ed2":[55,59]}
lines={
 "op1":["小二来壶酒","这一壶我敬你远走","客官慢些走","听我说完再上那舟"],
 "ed1":["你记得谁","记得三更却又忘了我是谁","你记得谁","牵着我的手却还问我是谁"],
 "op2":["风","借我东南风","吹开雾千重","送我回家中"],
 "ed2":["灯","亮在西窗","等你回","家","门还开着","饭还热"]
}

def publish():
    items=[]
    for code in NOTES:
        job=read(DIR/code/'job.json')
        assert job['status']=='completed'
        item=collect(code,job)
        for take,hook in zip(item['takes'],hooks[code]):
            take['hook']=hook
        k=REF[code]
        notes=[a for a,b,c,p,v,d in read_notes(k)[1] if c==0 and not d]
        count=len(''.join(lines[code]))
        assert count=={'op1':26,'ed1':30,'op2':16,'ed2':16}[code]
        ref=DIR.parent/"arrangements"/f"{k:03}"/"B"
        proof=read(ref/"receipt.json")
        assert proof['sha256']==sha(ref/"music.wav") and proof['original']==sha(DIR.parent/"original"/f"{k:03}.wav")
        item['ref']=dict(track=f"{k:03}",original=proof["original"],concert=proof["sha256"],lines=lines[code],times=[round(a/70,3) for a in notes[:count+1]])
        items.append(item)
    with ZipFile(DIR/'songs.zip','w',ZIP_STORED) as z:
        for s in items:
            code=s["code"]
            name=("主题曲" if code.startswith('op') else "片尾曲")+code[-1]+" "+s["title"]
            for t in s["takes"]:
                z.write(DIR/code/(t["version"]+".mp3"),name+" "+t["version"]+".mp3")
            z.writestr(name+".txt",s['title']+"\nSuno 第一轮文字小样 · 歌词原稿\n\n"+s['lyrics'])
    with ZipFile(DIR/'songs.zip') as z:
        assert not z.testzip() and len(z.namelist())==12
    save(DIR/'listening.json',items)
    print([(s['code'],s['ref']['times'][-1]) for s in items])

if __name__=="__main__":
    publish()
