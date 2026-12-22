"""剧内试听。使用独立媒体服务的 Suno 队列，绝不自动重投。"""
import os
import uuid
import sys
from pathlib import Path
from urllib.parse import quote

from produce import HERE, HttpClient, invoke, read, save, sha

BASE = "http://127.0.0.1:8770"
DIR = HERE / "themes"


def service(method, route, body=None, key=None, out=None, digest=None):
    def call():
        token = os.getenv("SUNO_SERVICE_TOKEN") or Path(
            "C:/workspace/media_generation_service/.audit/service_requests/suno_browser_service/service-token.txt"
        ).read_text().strip()
        headers = {"Authorization": "Bearer " + token}
        if key:
            headers["Idempotency-Key"] = key
        with HttpClient(timeout=90) as http:
            r = http.request(method, BASE+route, headers=headers, json=body)
            r.raise_for_status()
        if not out:
            return r.json()
        tmp = out.with_suffix(".part")
        tmp.write_bytes(r.content)
        if sha(tmp) != digest:
            raise ValueError("下载校验失败")
        tmp.replace(out)
        return dict(path=str(out), sha256=digest, size=len(r.content))
    return invoke(method+" "+route, dict(service=BASE,body=body,key=key,destination=str(out),sha256=digest),call)


def process(code, submit=False):
    folder = DIR / code
    source = (DIR/(code+".txt")).read_text(encoding="utf-8-sig").strip()
    title, style, lyrics = source.split("\n", 2)
    body = dict(title=title, prompt=style, lyrics=lyrics.strip(), mode="advanced", instrumental=False,
                format="mp3", options={"model":"v6.1"})
    folder.mkdir(exist_ok=True)
    sent, status = folder/"request.json", folder/"job.json"
    if not sent.exists():
        if not submit:
            return
        plan = service("POST","/v1/plan",body)
        print(str(plan)[:300])
        if not plan.get("schema_valid"):
            raise ValueError(plan)
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, "xianjian_retake/season1/themes/"+code+"/v1"))
        save(sent, dict(key=key,body=body,authorization="用户要求用 Suno 生成仙剑主题曲和片尾曲供本人试听"))
        job = service("POST","/v1/jobs",body,key)
    else:
        if read(sent)["body"] != body:
            raise ValueError("请保留送审原稿")
        if not status.exists():
            raise RuntimeError("需核对原任务，请勿重提")
        job = service("GET","/v1/jobs/"+read(status)["id"])
    save(status, job)
    print(code,job["id"],job["status"],job.get("error"),job.get("next_action"),str(job.get("files"))[:325])
    return job


if __name__=="__main__":
    for code in sys.argv[2:]:
        process(code,sys.argv[1]=="submit")
