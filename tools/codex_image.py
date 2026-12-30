"""HTTP compatibility client. Implementation: media_generation_service."""
from pathlib import Path
import argparse
import sys
if __package__ in {None, ""}:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from tools.media_client import MediaClient
from tools.service_request import RequestLog
PROVIDER = "codex_imagegen"
OPERATION = "image_gen"
DEFAULT_TIMEOUT = 900
INSTRUCTION = """你是出图执行器。只做一件事：调用一次内置 image_gen 工具生成一张图片。

- 图片描述原样使用下方 <prompt> 里的全文，不增删、不改写、不翻译。
{refs}{transparent}- 不运行任何 shell 命令，不读写文件，不调用其他工具，不搜索网络，不提问。
- 生成后只回复 DONE；工具失败或被拒时只回复 FAILED: 加原因。

<prompt>
{prompt}
</prompt>
"""
SETTLE_GRACE_S = 15
_MODULE = 'codex_image'
def api_key():
    return "managed-by-media-service"
def __getattr__(name):
    if name.startswith('__'): raise AttributeError(name)
    return lambda *args, **kwargs: MediaClient().provider(_MODULE, name, args, kwargs)
def main():
    argv = sys.argv[1:]
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--out')
    parser.add_argument('--prompt')
    parser.add_argument('--prompt-file')
    parser.add_argument('--ref', action='append', default=[])
    options, _ = parser.parse_known_args(argv)
    if options.out:
        prompt = (Path(options.prompt_file).read_text(encoding='utf-8')
                  if options.prompt_file else options.prompt)
        def generate():
            reply = MediaClient().provider_cli(_MODULE, argv)
            if reply.get("returncode") == 0 and Path(options.out).is_file():
                reply = {**reply, "localArtifact": RequestLog.file(Path(options.out))}
            return reply
        result = RequestLog(Path(options.out)).invoke(PROVIDER, OPERATION, {
            'argv': argv, 'prompt': prompt, 'references': [Path(p) for p in options.ref],
            'output': options.out, 'transport': 'media_generation_service provider CLI',
        }, generate)
    else:
        result = MediaClient().provider_cli(_MODULE, argv)
    print(result.get('stdout',''),end='')
    print(result.get('stderr',''),end='',file=sys.stderr)
    return result.get('returncode',0)

if __name__ == "__main__":
    raise SystemExit(main())
