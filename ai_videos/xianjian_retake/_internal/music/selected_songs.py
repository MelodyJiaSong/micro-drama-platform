from pathlib import Path
from zipfile import ZipFile,ZIP_STORED
import re
from parts import export
from song_review import DIR,AD,read,save,sha,publish

def update():
    publish()
    items=read(DIR/"listening.json")
    d=AD/"ed2"
    j=read(d/"job.json")
    assert j["status"]=="completed" and j["applied_options"]["cover"]["asset_id"]==read(d/"asset.json")["id"]==items[3]["ref"]["original"]
    versions=[]
    for i,f in enumerate(j["files"]):
        version="AB"[i]
        assert f["song_url"]==j["song_urls"][i] and sha(d/(version+".mp3"))==f["sha256"]
        versions.append(dict(version=version,sha256=f["sha256"],hook=[18,19][i]))
    ed=dict(code="ed0",title="灯还亮着",intent="归家调 · 实机 087",sources="G025 婶婶床畔　/　G030 余杭码头",
            story="把床前的低音和海边的脚步，唱成婶婶在窗口等的一盏灯。",
            lyrics=re.sub(r"^\[.*?\]\n?", "",j["request"]["lyrics"],flags=re.M),takes=versions,ref=items[3].pop("ref"))
    new=[ed]
    o=DIR/"overture"
    if (o/'receipt.json').exists():
        proof=read(o/'receipt.json')
        assert sha(o/"music.wav")==proof["sha256"] and sha(o/"score.json")==proof["score"]
        op=dict(code="op0",title="回首是余杭",intent="独立器乐主题 · 024 / 031 / 077",
               story="双簧管先问，单簧管笑着回答。水月宫和客栈的起句，原来只隔着一个转身。",
               lyrics="00:00　水月宫 024，双簧管起句\n00:09　余杭客栈 031，单簧管与拨弦\n00:26　莲池 077，弦乐拉开水面\n00:42　新写的八小节主题，长笛领奏\n00:59　大提琴回忆水月宫\n01:08　主题再现，弦乐与圆号合奏\n01:25　尾声，客栈与水月宫一问一答",
               sources="三段原旋律移至 D 小调，保留各自的节奏轮廓。",
               takes=[dict(version="A",hook=67.9,sha256=proof["sha256"])])
        new.insert(0,op)
        with ZipFile(DIR/"themes.zip","w",ZIP_STORED) as z:
            z.write(export(o),"主题曲 回首是余杭.mid")
            z.write(o/"music.wav","主题曲 回首是余杭.wav")
            z.writestr("主题曲 回首是余杭.txt",op["sources"]+"\n"+op["lyrics"])
            z.writestr("片尾曲 灯还亮着.txt",ed["sources"]+"\n"+ed["lyrics"])
            for version in "AB":
                z.write(d/(version+".mp3"),"片尾曲 灯还亮着 "+version+".mp3")
        with ZipFile(DIR/"themes.zip") as z:assert not z.testzip()
    save(DIR/"listening.json",new+items)
    print([s['title'] for s in new+items])

if __name__=="__main__":
    update()

