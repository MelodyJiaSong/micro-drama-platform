from fastapi import APIRouter, Request, Response
from libs.application.commands.publisher__command import PublisherCommand

router = APIRouter()


@router.api_route('/api/publisher/{path:path}', methods=['GET', 'POST'])
async def publisher(request: Request, path: str):
    status, body, content_type = await PublisherCommand().forward(
        request.method, path, str(request.query_params), request.stream(), request.headers.get('content-type'))
    return Response(body, status_code=status, media_type=content_type)
