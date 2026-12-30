from episode import *
qc=u/'qc'
for mode in sys.argv[1:]:
 st,item=mode.split('/')
 run=Path(read(qc/'runs.json')[st])
 task=run/'items'/f'{item}__a.md'
 assert task.is_file() and (run/'materials/lines.md').exists()
 f=run/'work'/f'{item}_dispatch.md'
 f.write_text(task.read_text('utf8')+'''
仅在本轮独立审片。根目录相对位置 ai_videos/xianjian_retake/episodes/ep01/_internal/island_v4/lotus_acting135。审查为实际已剪影片的放映投影。首看观众严格遵守盲审。母语听感只读 lines.md 并核对适用性。其他人可用 review135.mp4（音画原件）和 qc/film/page01–13.jpg（顺序，无剧情提示）、本轮 materials/scenes 下 *_look*.jpg、*_play*.jpg 及单镜拼图。没有可感知的音频就据实标明未听，不得用台词表、波形推测代替实际听觉。只在自己指定的报告和工作子目录写入，不生成新媒体、不使用外部服务或本地模型、不改其他文件、不另开审查单。保持主仓现有文件不动。完成时本人运行任务书里的 tick 和核对，回复简要结论和未覆盖项。
''',encoding='utf8',newline='\n')
 sp.run([sys.executable,'tools/review_run.py','dispatch',str(run),item,'--slot','a','--runner','codex','--model','codex','--prompt-file',str(f),'--context','全新独立上下文 · Codex，fork_turns=none','--note','用审查单任务书与片源位置独立审查。'],check=True)
