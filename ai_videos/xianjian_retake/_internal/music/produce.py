"""Submit supplied scores to the media service and recover by deterministic request ID."""
import json
import sys
import time
import uuid
import wave
from pathlib import Path

from arrange import HERE, arrange
from collect import read, sha

sys.path.insert(0, str(HERE.parents[3]))
from tools.media_client import MediaClient, HttpClient
from tools.service_request import RequestLog

CLIENT = MediaClient()
LOG = RequestLog(HERE)


def invoke(action, payload, call):
    return LOG.invoke("media_generation_service", action, {"service":CLIENT.url, **payload}, call)


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False, separators=(",",":"))+"\n", encoding="utf8")
    tmp.replace(path)


def produce(track, version, model):
    k = track["id"]
    base = HERE / ("concert" if "--stage" in sys.argv else "arrangements") / f"{k:03}" / version
    base.mkdir(exist_ok=True,parents=True)
    score = arrange(k,version,track["sha256"])
    sheet, receipt, audio = base/"score.json", base/"receipt.json", base/"music.wav"
    if sheet.exists() and read(sheet)!=score:
        raise RuntimeError(f"{sheet} changed; keep previous score")
    if not sheet.exists():
        save(sheet,score)
    digest = sha(sheet)
    if receipt.exists() and audio.is_file() and read(receipt)["sha256"]==sha(audio):
        assert read(receipt)["score"] == digest
        return
    rid = str(uuid.uuid5(uuid.NAMESPACE_URL,"xianjian/score/v1/"+digest))
    request = base/"request.json"
    route = "/v1/jobs/"+rid
    if not request.exists():
        meta = dict(path=str(sheet),size=sheet.stat().st_size,sha256=digest)
        asset = invoke("POST /v1/assets",meta,lambda: CLIENT.upload(sheet))
        assert asset["sha256"]==digest
        brief = "按原声部及实机节拍演奏" if version=="A" else "保留主旋律，变化配器、力度和伴奏层次"
        body = dict(model=model, request_id=rid, prompt=f"仙剑实录 {k:03} · {version} · {brief}。按所附演奏谱逐音演奏。",
                    options={"reference_asset_id":asset["id"]}, authorization="用户指定由当前 Codex 制作每首实机配乐的忠实与改编两个乐团版，供剧内试听选用。")
        save(request,body)
        job = invoke("POST /v1/jobs",body,lambda: CLIENT.generate(**body))
    else:
        assert read(request)["request_id"]==rid
        job = invoke("GET "+route,{},lambda: CLIENT.request("GET",route))
    deadline = time.monotonic()+90
    while job["state"] in ("queued","running") and time.monotonic()<deadline:
        time.sleep(1.25)
        job = invoke("GET "+route,{},lambda: CLIENT.request("GET",route))
    if job["state"]!="completed" or job["id"]!=rid:
        raise RuntimeError((rid,job.get("error"),job["state"]))
    info = job["result"]
    assert info["events"]==len(score["notes"]) and info["ticks"]==score["ticks"]
    url = route+"/artifacts/music.wav"
    assert any(a["url"]==url for a in job["artifacts"])
    def download():
        with HttpClient(timeout=90) as http:
            res=http.get(CLIENT.url+url,headers=CLIENT.headers)
            res.raise_for_status()
        temp = audio.with_suffix(".tmp")
        temp.write_bytes(res.content)
        assert sha(temp)==info["sha256"]
        with wave.open(str(temp),"rb") as h:
            assert h.getnchannels()==2 and h.getframerate()==44100
            assert h.getnframes()==score["ticks"]*630+88200 and h.getsampwidth()==3
        temp.replace(audio)
        return dict(file=str(audio),sha256=info["sha256"],bytes=audio.stat().st_size)
    invoke("GET "+url,{"target":str(audio)},download)
    save(receipt,dict(track=k,version=version,original=track["sha256"],request_id=rid,
                      score=digest,melody=score["melody"],performance=score["performance"],**info))
    print(k,version,info["events"],rid,flush=True)


if __name__=="__main__":
    catalog = invoke("GET /v1/models",{},lambda: CLIENT.request("GET","/v1/models"))
    model, = [m["id"] for m in catalog["models"] if m.get("provider")=="score" and m["kind"]=="music" and m["available"]]
    ids=[int(x) for x in sys.argv[1:] if x not in ("--stage","--only-b")]
    tracks=read(HERE/"catalog.json")["tracks"]
    for k in ids or [t["id"] for t in tracks]:
        track, = [t for t in tracks if t["id"]==k]
        assert sha(HERE/"original"/f"{k:03}.wav")==track["sha256"]
        for version in ("B" if "--only-b" in sys.argv else "AB"):
            produce(track,version,model)
