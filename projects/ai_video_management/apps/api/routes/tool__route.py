"""HTTP-only gateway; provider execution and artifacts belong to Media Service."""
import os
import json
import sys
from pathlib import Path
import httpx
from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse, StreamingResponse
from starlette.background import BackgroundTask
sys.path.insert(0, str(Path(__file__).resolve().parents[5]))
from tools.production_checklist import ChecklistError, VideoSubmissionGate, ROOT

router = APIRouter()

@router.api_route('/api/tools', methods=['GET'])
@router.api_route('/api/tools/{rest:path}', methods=['GET', 'POST'])
async def proxy(request: Request, rest: str = ''):
    content = await request.body()
    payload = {}
    if request.method == 'POST':
        try:
            payload = json.loads(content or b'{}')
            target = payload.pop('production_target', None)
            if rest == 'generate' and payload.get('kind') == 'video':
                VideoSubmissionGate.require(target)
            elif rest == 'jimeng/submit':
                identifier = str(payload.get('submit_id', ''))
                if not identifier or any(c not in '0123456789abcdefABCDEF-' for c in identifier):
                    raise ChecklistError('无效的预备任务ID')
                record = ROOT / '.audit/checklist_prepared' / (identifier + '.json')
                if not record.exists():
                    raise ChecklistError('缺少本地任务类型记录，请重新预备参数后提交')
                if json.loads(record.read_text(encoding='utf-8'))['mode'] in VideoSubmissionGate.VIDEO_MODES:
                    VideoSubmissionGate.require(target)
            elif rest == 'run' and payload.get('action') in {'submit', 'generate', 'run'}:
                VideoSubmissionGate.require(target)
            content = json.dumps(payload).encode('utf-8')
        except (ChecklistError, ValueError, TypeError) as exc:
            return JSONResponse({'detail': {'kind': 'production_checklist_required', 'message': str(exc)}}, status_code=409)
    url = os.environ.get('MEDIA_SERVICE_URL', 'http://127.0.0.1:8771').rstrip('/')
    token_file = Path(os.environ.get('MEDIA_SERVICE_TOKEN_FILE', str(Path(os.environ.get('LOCALAPPDATA', Path.home()))/'MediaGenerationService/client-token')))
    token = os.environ.get('MEDIA_SERVICE_TOKEN') or (token_file.read_text(encoding='utf-8').strip() if token_file.is_file() else '')
    headers = {'Authorization': 'Bearer '+token}
    for name in ('content-type', 'range', 'if-none-match', 'if-modified-since'):
        if name in request.headers: headers[name] = request.headers[name]
    client = httpx.AsyncClient(timeout=1900, trust_env=False)
    try:
        upstream = await client.send(client.build_request(request.method, url+request.url.path,
            params=request.query_params, headers=headers, content=content), stream=True)
    except httpx.HTTPError:
        await client.aclose()
        return JSONResponse({'detail': {'message': '媒体生成服务未连接，请启动 media_generation_service。'}}, status_code=503)
    if request.method == 'POST' and rest == 'jimeng/prepare' and upstream.status_code < 300:
        prepared = json.loads(await upstream.aread())
        identifier = str(prepared.get('submit_id', ''))
        if identifier and all(c in '0123456789abcdefABCDEF-' for c in identifier):
            record = ROOT / '.audit/checklist_prepared' / (identifier + '.json')
            record.parent.mkdir(parents=True, exist_ok=True)
            record.write_text(json.dumps({'mode': payload.get('mode')}), encoding='utf-8')
    async def close():
        await upstream.aclose()
        await client.aclose()
    allowed = {'content-type', 'content-length', 'content-range', 'accept-ranges', 'etag', 'last-modified', 'content-disposition', 'x-content-type-options'}
    async def body():
        if upstream.is_stream_consumed:
            yield upstream.content
        else:
            async for chunk in upstream.aiter_raw(): yield chunk
    return StreamingResponse(body(), status_code=upstream.status_code,
        headers={k:v for k,v in upstream.headers.items() if k in allowed}, background=BackgroundTask(close))
