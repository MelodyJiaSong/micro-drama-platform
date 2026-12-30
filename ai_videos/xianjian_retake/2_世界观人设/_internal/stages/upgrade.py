from pathlib import Path
exec(compile(Path(__file__).with_name("detail.py").read_text("utf-8-sig"),'detail.py','exec'))
args=sys.argv[sys.argv.index('--')+1:]
for tag in args or reg['buildings']:finish(tag)
