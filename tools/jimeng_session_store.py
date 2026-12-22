"""HTTP compatibility client. Implementation: media_generation_service."""
from pathlib import Path
import sys
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
LOGIN_HINT = "请运行 python tools/jimeng_session.py login；在弹出的即梦窗口正常登录，无需复制 Cookie"
_MODULE = 'jimeng_session_store'
def api_key():
    return "managed-by-media-service"
def __getattr__(name):
    if name.startswith('__'): raise AttributeError(name)
    return lambda *args, **kwargs: MediaClient().provider(_MODULE, name, args, kwargs)
def main():
    result=MediaClient().provider_cli(_MODULE, sys.argv[1:])
    print(result.get('stdout',''),end='')
    print(result.get('stderr',''),end='',file=sys.stderr)
    return result.get('returncode',0)

class SessionStore:
    def status(self): return MediaClient().provider('jimeng_session','status')

if __name__ == "__main__":
    raise SystemExit(main())
