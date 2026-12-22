"""使用剧内实录的原曲作 Suno 改编参考，保留新旧版本。"""
from songs import *
import hashlib
import mimetypes

REF = {"op1":31, "op2":77, "ed1":24, "ed2":87}
AD = DIR/"adapted"
AD.mkdir(exist_ok=True)
AUTH="如原曲被拒，用已完成的本地乐团改编版代替。用户确认有权将这些游戏原曲上传 Suno 并改编，要求强烈融入实机原曲的曲调和节奏。"


def asset(code):
    k=REF[code[:3]]
    track=next(t for t in read(HERE/"catalog.json")["tracks"] if t["id"]==k)
    source=HERE/"original"/f"{k:03}.wav"
    digest=sha(source)
    assert digest==track["sha256"]
    if code.endswith("b"):
        ref=HERE/"arrangements"/f"{k:03}"/"B"
        receipt=read(ref/"receipt.json")
        assert receipt["original"]==digest and receipt["track"]==k
        source=ref/"music.wav"
        digest=sha(source)
        assert digest==receipt["sha256"]
    meta=AD/code/"asset.json"
    if meta.exists():
        data=read(meta)
    else:
        def upload():
            import urllib.request
            token=os.getenv("SUNO_SERVICE_TOKEN") or Path("C:/workspace/media_generation_service/.audit/service_requests/suno_browser_service/service-token.txt").read_text().strip()
            boundary=uuid.uuid4().hex
            parts=[f'--{boundary}\r\nContent-Disposition: form-data; name="rights_confirmed"\r\n\r\ntrue\r\n'.encode(),
                   f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="XJ{code}{k:03}.wav"\r\nContent-Type: audio/wav\r\n\r\n'.encode(),
                   source.read_bytes(),f'\r\n--{boundary}--\r\n'.encode()]
            req=urllib.request.Request(BASE+"/v1/assets",data=b"".join(parts),headers={"Authorization":"Bearer "+token,"Content-Type":"multipart/form-data; boundary="+boundary})
            with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(req,timeout=60) as response:
                import json
                return json.load(response)
        data=invoke("POST /v1/assets",dict(service=BASE,path=str(source),sha256=digest,size=source.stat().st_size,rights_confirmed=True,authorization=AUTH),upload)
        save(meta,data)
    assert data["id"]==digest and data["rights_confirmed"]
    return digest


def run(code,mode):
    folder=AD/code
    folder.mkdir(exist_ok=True)
    aid=asset(code)
    if mode=="asset":
        print(code,aid)
        return
    title,style,lyrics=(AD/(code[:3]+".txt")).read_text(encoding="utf-8-sig").strip().split("\n",2)
    body=dict(title=title,prompt=style,lyrics=lyrics.strip(),mode="advanced",instrumental=False,
              format="mp3",options={"model":"v6.1"},references=[{"asset_id":aid}])
    sent,receipt=folder/"request.json", folder/"job.json"
    if not sent.exists():
        if mode!="submit": return
        plan=service("POST","/v1/plan",body)
        print(plan.get("warnings"))
        assert plan["schema_valid"] and not plan["automation_paused"] and plan["references"]
        key=str(uuid.uuid5(uuid.NAMESPACE_URL,"xianjian_retake/season1/by-score/"+code+"/v1"))
        save(sent,dict(body=body,key=key,authorization=AUTH))
        job=service("POST","/v1/jobs",body,key)
    else:
        assert read(sent)["body"]==body
        job=service("GET","/v1/jobs/"+read(receipt)["id"])
        if mode=="resume":
            assert not job["song_urls"] and job["status"]=="needs_attention" and job["error"]["code"] in {"ui_changed","ui_ambiguous","TimeoutError","unverified_option","form_changed","reference_rights_required","reference_unconfirmed","Error"}
            job=service("POST","/v1/jobs/"+job["id"]+"/resume",{})
    save(receipt,job)
    print(code,job["id"],job["status"],job.get("error"),job.get("song_urls"))
    return job


if __name__=="__main__":
    for code in sys.argv[2:]:
        run(code,sys.argv[1])


