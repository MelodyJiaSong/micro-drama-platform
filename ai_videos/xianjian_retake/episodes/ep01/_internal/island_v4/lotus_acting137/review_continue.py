from episode import *
import os,datetime
sys.path.insert(0,str(Path('tools').resolve()))
import review_runtime,qc_review_run
# Keep the repository's audited isolated executor and permission profile.
# Select the installed Codex 0.180.0 runtime for this process only.
cli=Path(os.environ['APPDATA'])/'npm/node_modules/@openai/codex/node_modules/@openai/codex-win32-x64/vendor/x86_64-pc-windows-msvc/bin/codex.exe'
ver=sp.check_output([str(cli),'--version']).decode().strip()
assert ver=='codex-cli 0.180.0'and cli.is_file()
def selected(who):
 assert who=='codex';return str(cli)
review_runtime.executable=selected
stage,*ids=sys.argv[1:]
run=Path(read(u/'qc/runs.json')[stage]).resolve()
audit=Path('.audit/adhoc_agents')/datetime.date.today().isoformat()/'qc_review'/run.name/'cli180'
audit.mkdir(parents=True,exist_ok=True)
write(audit/'runtime_choice.json',dict(path=str(cli),sha=sha(cli),version=ver,profile='independent_review',selection='Codex 桌面运行时未建立会话。沿用已安装且成功独立审查过 133 的 Codex CLI。保留同一项目审查器、文件权限、禁网和自签要求。'))
print(ver,stage,ids,'via tools/qc_review_run.py',flush=True)
import review_codex
assert len(ids)==1
slot=next(x['slots']['a']for x in read(run/'checklist.json')['items']if x['id']==ids[0])
assert slot['status']=='failed'
rid=review_codex.session_from_log(slot['agents'][-1]['reply'])
assert rid
sys.exit(qc_review_run.execute(run,ids,1,3600,False,str(audit.resolve()),'codex',resume_id=rid))
