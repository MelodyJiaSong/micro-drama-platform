"""Run unmodified project entry points with available cp312 libraries. Scope PAL's scratch path to this review."""
import sys, os, runpy, tempfile
from pathlib import Path
here = Path(__file__).resolve().parent
base = here.parents[1]
assert here.name == "pill02" and Path.cwd() == base.parents[4]
sys.path[:0] = [str(base), str(Path.cwd()), str(here), r"C:\workspace\ComfyUI\.venv\Lib\site-packages"]
os.environ['TEMP'] = os.environ['TMP'] = str(here)
tempfile.tempdir = str(here)
orig = tempfile.TemporaryDirectory
def local_scratch(*args, **kw):
    if kw.get('dir') == Path.cwd()/'.audit'/'island_pal98':
        kw["dir"] = here
    return orig(*args, **kw)
tempfile.TemporaryDirectory = local_scratch
if __name__ == '__main__':
    assert sys.flags.dont_write_bytecode
    if sys.argv[1] == 'info':
        import PIL, pydantic, yaml, ctypes, importlib.util
        from PIL import Image
        from tools import environment_review
        print(sys.executable, sys.version, PIL.__version__, pydantic.__version__, yaml.__version__, flush=True)
        print({name:bool(importlib.util.find_spec(name)) for name in ('numpy','playwright','websocket','scipy','psutil')})
        mem = (ctypes.c_uint64 * 8)()
        mem[0] = 64
        ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(mem))
        print('total avail phys, total avail commit GB:', [round(x/2**30,2) for x in mem[1:5]])
    else:
        sys.argv.pop(0)
        if sys.argv[0] == 'trial':
            sys.argv[0] = str(base/'trial.py')
            sys.argv.insert(1,'pill02')
        sys.path.insert(0,str(Path(sys.argv[0]).resolve().parent))
        runpy.run_path(sys.argv[0], run_name="__main__")
