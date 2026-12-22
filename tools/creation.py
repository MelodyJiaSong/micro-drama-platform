"""HTTP compatibility client. Implementation: media_generation_service."""
from pathlib import Path
import sys
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
KINDS = {"voice": "audio", "voice_direction": "audio_omni", "music": "music", "video": "video"}
_MODULE = 'creation'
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

class Creation:
    def __init__(self,target): self.target=Path(target)
    def generate(self,*args,**kwargs): return MediaClient().provider('creation','generate',args,{**kwargs,'target':self.target})
    def result(self,*args,**kwargs): return MediaClient().provider('creation','result',args,{**kwargs,'target':self.target})

if __name__ == "__main__":
    raise SystemExit(main())
