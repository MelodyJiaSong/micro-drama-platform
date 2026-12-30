from code import *
s=Path(__file__).resolve().parents[4]/'2_世界观人设/_internal/stages'
(s/'verify685.py').write_text((s/'reopen_sets.py').read_text('utf-8-sig').replace("root/'ai_videos/xianjian_retake/_internal/asset_registry.json'","Path(__file__).with_name('candidate.json')").replace("if b['site'] not in ('yuhang','shuiyue'):","if True:"),'utf8')
