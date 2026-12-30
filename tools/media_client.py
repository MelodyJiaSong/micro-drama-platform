"""HTTP-only client; no server imports, browser access or provider credentials."""
from __future__ import annotations
import json
import os
import uuid
import hashlib
from io import BytesIO
from pathlib import Path
import urllib.request
import urllib.error
from urllib.parse import quote, urlsplit


class HttpResponse:
    def __init__(self, status, content):
        self.status_code, self.content = status, content
        self.is_error = status >= 400
        self.text = content.decode('utf-8', errors='replace')
    def json(self): return json.loads(self.content)
    def raise_for_status(self):
        if self.is_error: raise RuntimeError(f'HTTP {self.status_code}: {self.text[:2000]}')


class HttpClient:
    """Standard-library transport so production scripts need no provider SDK."""
    def __init__(self, timeout=900, **kwargs): self.timeout=timeout
    def __enter__(self): return self
    def __exit__(self,*args): pass
    def get(self,url,**kwargs): return self.request('GET',url,**kwargs)
    def request(self, method, url, headers=None, json=None, files=None, **kwargs):
        import json as codec
        headers=dict(headers or {}); data=None
        if json is not None:
            data=codec.dumps(json).encode();headers['Content-Type']='application/json'
        if files:
            boundary=uuid.uuid4().hex;parts=[]
            for field,(name,stream) in files.items():
                name=Path(name).name.replace('"','').replace('\r','').replace('\n','')
                parts.extend([f'--{boundary}\r\nContent-Disposition: form-data; name="{field}"; filename="{name}"\r\nContent-Type: application/octet-stream\r\n\r\n'.encode(),stream.read(),b'\r\n'])
            parts.append(f'--{boundary}--\r\n'.encode());data=b''.join(parts)
            headers['Content-Type']='multipart/form-data; boundary='+boundary
        # The service can return literal Unicode filenames. Preserve existing escapes
        # and the query exactly when converting the path into an HTTP request target.
        parts = urlsplit(url)
        url = parts._replace(path=quote(parts.path, safe="/%:@!$&'()*+,;=-._~")).geturl()
        request=urllib.request.Request(url,data=data,headers=headers,method=method)
        opener=urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            with opener.open(request,timeout=self.timeout) as response:return HttpResponse(response.status,response.read())
        except urllib.error.HTTPError as exc:return HttpResponse(exc.code,exc.read())




class MediaClient:
    def __init__(self, url: str | None = None, token: str | None = None):
        self.url = (url or os.environ.get("MEDIA_SERVICE_URL", "http://127.0.0.1:8771")).rstrip("/")
        path = Path(os.environ.get("MEDIA_SERVICE_TOKEN_FILE", str(Path(os.environ.get("LOCALAPPDATA", Path.home())) / "MediaGenerationService/client-token")))
        token = token or os.environ.get("MEDIA_SERVICE_TOKEN") or (path.read_text(encoding="utf-8").strip() if path.is_file() else "")
        self.headers = {"Authorization": "Bearer " + token}

    def request(self, method: str, path: str, **kwargs):
        if method.upper() == 'POST' and path.startswith('/v1/provider/'):
            from tools.production_checklist import VideoSubmissionGate, VIDEO_TARGET
            body = dict(kwargs.get('json') or {})
            target = body.pop('production_target', None) or VIDEO_TARGET.get()
            module, operation = path.removeprefix('/v1/provider/').split('/', 1)
            options = dict(body.get('kwargs') or {})
            options['target'] = target
            options.pop('out', None)
            VideoSubmissionGate.provider(module, operation, tuple(body.get('args') or []), options)
            kwargs['json'] = body
        if method.upper() == 'POST' and path == '/v1/jobs':
            from tools.production_checklist import VideoSubmissionGate
            body = dict(kwargs.get('json') or {})
            target = body.pop('production_target', None)
            if VideoSubmissionGate.video_model(str(body.get('model', ''))):
                VideoSubmissionGate.require(target)
            kwargs['json'] = body
        with HttpClient(timeout=kwargs.pop("timeout", 900), trust_env=False) as client:
            response = client.request(method, self.url + path, headers=self.headers, **kwargs)
        if response.is_error:
            raise RuntimeError(f"Media service HTTP {response.status_code}: {response.text[:2000]}")
        return response.json()

    def upload(self, path: Path, *, expected_sha256: str | None = None) -> dict:
        if expected_sha256 is not None:
            data = path.read_bytes()
            if hashlib.sha256(data).hexdigest() != expected_sha256:
                raise ValueError('上传原件已变更，未发送')
            with BytesIO(data) as stream:
                return self.request("POST", "/v1/assets", files={"file": (path.name, stream)})
        with path.open("rb") as stream:
            return self.request("POST", "/v1/assets", files={"file": (path.name, stream)})

    def generate(self, model: str, prompt: str, options: dict | None = None, *, authorization: str, request_id: str | None = None, production_target: str | None = None) -> dict:
        return self.request("POST", "/v1/jobs", json={"request_id": request_id or str(uuid.uuid4()), "model": model,
            "prompt": prompt, "options": options or {}, "authorization": authorization, "production_target": production_target})

    def download(self, job_id: str, directory: Path) -> list[str]:
        job = self.request("GET", f"/v1/jobs/{job_id}")
        directory.mkdir(parents=True, exist_ok=True)
        files = []
        for item in job.get("artifacts", []):
            name = item["name"]
            if Path(name).name != name:
                raise ValueError("Invalid artifact name")
            with HttpClient(timeout=300, trust_env=False) as client:
                response = client.get(self.url + item["url"], headers=self.headers)
                response.raise_for_status()
            target = directory/name
            if target.exists() and target.read_bytes() != response.content:
                raise FileExistsError(str(target))
            target.write_bytes(response.content)
            files.append(str(target))
        return files

    def provider(self, module: str, operation: str, args: tuple = (), kwargs: dict | None = None):
        """Pipeline compatibility; exchange bytes/asset IDs, never a shared filesystem."""
        kwargs=dict(kwargs or {}); destinations={}; default_directory=None
        from tools.production_checklist import VideoSubmissionGate
        VideoSubmissionGate.provider(module, operation, args, kwargs)
        output_names={'target','out','dest'}
        positional_outputs={('codex_image','generate'):{0},('codex_image','render'):{2},('image_fetch','download'):{1},
            ('image_fetch','wait_download'):{2},('hyper3d_fetch','download'):{2},
            ('transport','download'):{2}}
        def encode(value, output=False, base=None):
            nonlocal default_directory
            if isinstance(value,Path):
                path=value.resolve()
                if output:
                    identifier=str(uuid.uuid5(uuid.NAMESPACE_URL,str(path)))
                    destinations[identifier]=path;default_directory=default_directory or path.parent
                    return {'$output':identifier,'name':path.name}
                if path.suffix.lower()=='.json' and path.is_file():
                    default_directory=default_directory or path.parent
                    return {'$manifest':True,'name':path.name,'content':encode(json.loads(path.read_text(encoding='utf-8-sig')),base=path.parent)}
                if path.is_file():return {'$asset':self.upload(path)['id']}
                return str(path)
            if isinstance(value,(list,tuple)):return [encode(v,base=base) for v in value]
            if isinstance(value,dict):
                if '__cli_output__' in value:return encode(Path(value['__cli_output__']),output=True)
                return {k:encode(v,base=base) for k,v in value.items()}
            if isinstance(value,str) and base and len(value)<512:
                for candidate in [base/value,Path.cwd()/value]:
                    if candidate.is_file():return encode(candidate)
            return value
        encoded_args=[encode(v, index in positional_outputs.get((module,operation),set())) for index,v in enumerate(args)]
        encoded_kwargs={k:encode(v,k in output_names) for k,v in kwargs.items()}
        body={'args':encoded_args,'kwargs':encoded_kwargs,'origin_owner':str(default_directory or Path.cwd())}
        from tools.production_checklist import VIDEO_TARGET
        local_target = kwargs.get('target') or kwargs.get('out') or VideoSubmissionGate.option(args, '--target') or VideoSubmissionGate.option(args, '--out') or VIDEO_TARGET.get()
        body['production_target'] = str(local_target) if local_target else None
        # Uploaded asset IDs vary, so the stable key derives from caller arguments.
        def identity(value, output=False):
            if isinstance(value,Path):return {'path':str(value.resolve()),'sha256':hashlib.sha256(value.read_bytes()).hexdigest() if value.is_file() and not output else None}
            if isinstance(value,(tuple,list)):return [identity(v) for v in value]
            if isinstance(value,dict):return {k:identity(v) for k,v in value.items()}
            return value
        source=json.dumps([module,operation,[identity(v,i in positional_outputs.get((module,operation),set())) for i,v in enumerate(args)],{k:identity(v,k in output_names) for k,v in kwargs.items()}],sort_keys=True,default=str)
        if module == 'transport' and operation == 'dreamina' and args and args[0] == 'multimodal2video':
            attempt = os.environ.get('MEDIA_GENERATION_ATTEMPT', '').strip()
            if attempt:
                source += '\0attempt=' + str(uuid.UUID(attempt))
        readonly=operation in {'query','result','status','ensure','catalog','model_catalog','build','prepare','unpack','validate_request','_payload','_url_of','wait','wait_download','download','inline','post_json','_api','http'}
        # Polls, balance reads and OAuth must reach Dreamina again, not replay a cached response.
        if module == 'transport' and operation == 'dreamina' and args and args[0] in {'query_result', 'user_credit', 'login'}:
            readonly = True
        body['request_id']=str(uuid.uuid4() if readonly else uuid.uuid5(uuid.NAMESPACE_URL,source))
        result=self.request('POST',f'/v1/provider/{module}/{operation}',json=body,timeout=1900)
        mappings={}
        for item in result.get('files',[]):
            destination=destinations.get(item.get('output')) or (default_directory/item['name'] if default_directory else None)
            if destination is None:continue
            with HttpClient(timeout=300,trust_env=False) as client:
                response=client.get(self.url+item['url'],headers=self.headers);response.raise_for_status()
            destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(response.content)
            mappings[item.get('server_path','')]=str(destination)
        def translate(value):
            if isinstance(value,list):return [translate(v) for v in value]
            if isinstance(value,dict):return {k:translate(v) for k,v in value.items()}
            return mappings.get(value,value) if isinstance(value,str) else value
        return translate(result['value'])

    def provider_cli(self, module: str, argv: list[str]):
        values=[];output=False
        for arg in argv:
            path=Path(arg)
            if output:
                # CLI output arguments use the same output marker as Python calls.
                values.append({'__cli_output__':str(path.resolve())});output=False
            elif not arg.startswith('-') and path.is_file():values.append(path)
            else:values.append(arg)
            if arg in {'--out','--target'}:output=True
        # Convert CLI output markers through a named target parameter, then place them back in argv.
        return self.provider(module,'cli',tuple(values))
