"""只取回已有任务，按歌曲链接认领 A/B，写入独立试听索引。"""
import re
import time
from songs import DIR, process, quote, read, save, service, sha

NOTES = {
    "op1": ("客栈里的侠客梦", "G001 · 余杭客栈 031", "从板凳上拔不出剑的小二，到听见人喊还会回头的大侠。"),
    "op2": ("出海求药", "G025–031 · 海路 087　/　G034–037 · 莲池 077", "逍遥第一次离开余杭，只求婶婶醒来再骂他一场。"),
    "ed1": ("灵儿的独白", "G046–047 · 水月宫 024　/　G058、G065–066", "他记得赴三更之约，却要她重新说一遍自己的名字。"),
    "ed2": ("婶婶的夜话", "G001 · 余杭客栈 031　/　G025 · 床边 087", "打烊以后，明明只剩一个人，手一抖又多淘了一碗米。"),
}


def collect(code, job):
    folder = DIR / code
    req = read(folder/"request.json")["body"]
    assert all(job["request"][k] == req[k] for k in req if k != "title")
    assert job["request"]["title"] in (req["title"], req["title"]+" · suno-job-"+job["id"])
    intent, sources, story = NOTES[code]
    item = dict(code=code, title=req["title"], intent=intent, sources=sources, story=story,
                lyrics=re.sub(r"^\[.*?\]\n?", "", req["lyrics"], flags=re.M), takes=[])
    for f in job["files"]:
        assert f["name"]==f["song_url"].split("/")[-1]+".mp3"
        version="AB"[job["song_urls"].index(f["song_url"])]
        out = folder / (version+".mp3")
        if not out.exists():
            service("GET",f"/v1/jobs/{job['id']}/files/"+quote(f["name"],safe=""),out=out,digest=f["sha256"])
        assert sha(out)==f["sha256"] and out.stat().st_size==f["bytes"]
        item["takes"].append(dict(version=version,sha256=f["sha256"]))
    return item


if __name__=="__main__":
    for _ in range(65):
        items=[]
        active=False
        for code in NOTES:
            job=read(DIR/code/"job.json")
            if job["status"]!="completed":
                job=process(code)
            items.append(collect(code,job))
            if job["status"] not in ("completed","cancelled","needs_login","needs_attention","uncertain"):
                active=True
            if job["status"] in ("preparing","waiting","downloading","queued"):
                break
        for code in list(NOTES)[len(items):]:
            items.append(collect(code,read(DIR/code/"job.json")))
        save(DIR/"listening.json",items)
        print([len(i['takes']) for i in items],flush=True)
        if not active:
            break
        time.sleep(32)

