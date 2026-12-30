from code import *
f=Path(__file__).with_name("trails685.py")
edit(f,(" cmds=f.read", " if (out/'trace.json').exists():return\n cmds=f.read"),("stdin=sp.PIPE","bufsize=0,stdin=sp.PIPE"),("   finally:\n    if q.poll() is None:q.stdin.write(b'Q\\n');q.stdin.flush()",'''   except OSError:pass
   finally:
    try:
     if q.poll() is None:q.stdin.write(b'Q\\n');q.stdin.flush()
    except OSError:pass'''),("ThreadPoolExecutor(5)","ThreadPoolExecutor(7)"))

