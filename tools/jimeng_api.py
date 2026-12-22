"""HTTP compatibility client. Implementation: media_generation_service."""
from pathlib import Path
import sys
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.media_client import MediaClient
from tools.service_request import RequestLog

_MODULE = 'jimeng_api'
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

class JimengAPI:
    def __init__(self,target,cookie_file=None): self.target=Path(target)
    @staticmethod
    def prepare(*args,**kwargs): return MediaClient().provider('jimeng_api','prepare',args,kwargs)
    def submit(self,*args,**kwargs): return MediaClient().provider('jimeng_api','submit',args,{**kwargs,'target':self.target})
    def query(self,*args,**kwargs): return MediaClient().provider('jimeng_api','query',args,{**kwargs,'target':self.target})

if __name__ == "__main__":
    raise SystemExit(main())
