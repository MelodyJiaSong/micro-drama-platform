from pathlib import Path
import hashlib, json
from datetime import datetime, timezone

root = Path(__file__).resolve().parents[8]
film = Path('edu_videos/redian_xiangying/2026-12-11/03_production/t11_elephant_butchery')
folder = film / '_internal/reviews/visual_final455'
def load(p):
    return json.loads(p.read_text(encoding='utf-8'))
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def binding(p):
    return {'path': p.as_posix(), 'sha256': sha(root / p)}
audience = load(root / film / 'production/audience_reviews.json')
manifest = load(root / Path(audience['inputs']['video_phone_frames']))
video = root / Path(audience['inputs']['video'])
expected = '096ef49f7c598c5315eb7c62ee12e1a24a2223785c17605a062d4a1a48444411'
assert sha(video) == manifest['source']['sha256'] == expected
assert sha(root / film / '_internal/reviews/video455_096ef49f7c598c53.mp4') == expected
observations = {
    'V01': '3秒实际phone中现场石器与肋骨中文箭头、260万年前及模型估重限定均在；下方实际字幕古人类怎么靠石头为两行，不盖证据。视频1–5秒可见年代、工具和取肉问题依次换词。',
    'V02': '9秒实际phone显示不同于静态设计的航拍地形与下沿车辆，主字幕分析了埃塞俄比亚在证据图下。6–12秒密集抽样确见地形与车辆位置缓慢改变，日期、地点、现代遗址航拍身份固定可见。',
    'V03': '14秒实际phone显示原石到石片箭头、橙色刃缘，实际两行字幕锋利的边缘能割东西。12–16秒4fps亲看原石单独、石片中性边、最后橙边三个状态；未显示敲击过程。',
    'V04': '17.5秒实际phone中上方彩色拼合部分有箭头，图外部分拼合不等于完整复原限定保留；大字幕至今还能拼回原石不压图，16–19秒对应两组短句。',
    'V05': '21秒实际phone单石片示意的下缘橙色突出，大字幕就有了能切割的工具在下方。19–23秒4fps看到19.75秒仍为中性边、20秒已橙色高亮，示意身份始终存在。',
    'V06': '25.5秒实际phone的骨局部与放大框保留5厘米、2毫米尺和细痕指线；下方论文作者认为是石器切出来的两行字幕不遮图。逐秒看到前句骨上有细痕与后句解释切换。',
    'V07': '31秒实际phone保留左肋骨、右上石器、右下骨痕三图，当前正值字幕空白。另补看30.75–32.5秒，31.5/31.75秒确有下一条，32.25秒为我们贴近看这个现场，非整句缺失。',
    'V08': '38秒实际phone回到发掘现场，年代与石器/肋骨箭头仍清楚，实际字幕埃塞俄比亚这处约两百六十万年前为两行。34–42秒固定8秒重提第二条背景，换词无证据遮挡但连续母版有重复。',
    'V09': '44.5秒实际phone可找到双箭头所指并排纵痕，2毫米尺仍在，下方字幕能看到几道并排的细痕。实际native另亲看，编码未把尺度盖住；不能由此独立确定成因。',
    'V10': '50秒实际phone左原图显著纵槽、右原理示意平行线分开，原图低清及示意非新增细节说明保留；主字幕和里面的细条纹置于下方。实际native仍不能逐条确认真实槽内细纹。',
    'V11': '57秒实际phone拼合缩图、骨骼轮廓和拼合连线指引、0–2米尺可见，字幕研究者认为在下方。53–61秒五组字幕实际依次推进位置推断，图保持8秒固定，有图卡感；实际native也不能逐件验证所有连线。',
    'V12': '63.5秒实际phone石片与骨痕上下组合保留两图尺度和指引，字幕石片能切肉骨头上也有切痕在下方两行；64–65秒换成线索对上，图中能收回所总结的两端证据。',
    'V14': '68.5秒实际phone逐项列象是否被杀、是否一起分食都未确定，字幕是不是一起分食在下方。70.5/70.625秒末句目前还不能确定可见，70.75秒后主字幕消失，固定两项未知仍保留到尾部抽样。'
}
coverage = []
for row in manifest['files']:
    assert sha(root / row['path']) == row['sha256']
    coverage.append({'language': row['language'], 'shot': row['shot'], 'path': row['path'], 'observed': observations[row['shot']]})
assert len(coverage) == 13 and len({x['shot'] for x in coverage}) == 13
record = {
    'mechanism_version': 2, 'item': 'visual.final',
    'reviewer': '/root/visual_grader_455_r1', 'attested_by': '/root/visual_grader_455_r1',
    'runtime': 'codex', 'status': 'passed', 'frozen_at': datetime.now(timezone.utc).isoformat(),
    'blockers': [], 'scores': {'information': 3, 'appeal': 2, 'continuity': 2, 'effects_rhythm': 2, 'readability': 2},
    'inputs': {k: binding(Path(audience['inputs'][k])) for k in ['video', 'edit_timeline', 'subtitles', 'creative_plan', 'video_phone_frames']},
    'report': binding(folder / 'report.md'),
    'phone_review': {
        'size': [360, 640],
        'method': '本人先以view_image逐张亲看13张本次实际编码抽出的360×640完整phone图；后亲看实际native V09/V10/V11。随后用重新get_metadata获得的新source_ref，video_view全片1fps翻完7页71图，并在6–16秒、19–23秒4fps、30.75–32.5秒4fps与70.5–71秒8fps补看；共138张视频图像块实际亲看，非旧设计图继承。',
        'manifest': binding(Path(audience['inputs']['video_phone_frames'])), 'coverage': coverage
    },
    'coverage': {
        'scope': 'actual_video', 'duration_seconds': 71,
        'method': 'Video Understanding: new source_ref sediment://file_00000000998081f592f80429fc430720 bound to SHA096ef49f7c598c5315eb7c62ee12e1a24a2223785c17605a062d4a1a48444411; frames only at360×640. Full0–71s1fps71frames across7pages, all next_cursor consumed; additional6–16s4fps40frames,19–23s4fps16frames,30.75–32.5s4fps7frames,70.5–71s8fps4frames. All138imageblocks emitted and visually inspected. Actual encoded phone13 and native3 also inspected. Temporal sampling plus dense motion review, not24fps realtime playback or exhaustive per-frame QC. No audio perception claim.',
        'ranges': [[0, 71]], 'motion_reviewed': True, 'unverified': [],
        'sampled_windows': [{'range': [0, 71], 'fps': 1, 'frames': 71}, {'range': [6, 16], 'fps': 4, 'frames': 40}, {'range': [19, 23], 'fps': 4, 'frames': 16}, {'range': [30.75, 32.5], 'fps': 4, 'frames': 7}, {'range': [70.5, 71], 'fps': 8, 'frames': 4}]
    },
    'limitations': [
        '只对当前中文71秒母版作视觉审查；未覆盖英语或不同编码/拆分文件。',
        '全时域抽样和关键动作密看不等于逐帧1704帧检查或真人24fps连续播放，不证明所有亚秒编码故障不存在。',
        '未请求或听取音轨；用户已批准中文v2与技术音轨保留另记，不作为本人听审。',
        '57秒固定真实证据布局、8秒原理图仅离散显现，23–71秒连续48秒静态来源，整体图卡感仍明显；该编辑判断不是CTR或留存测试。',
        'V10不能逐条确认原图真实内部细纹，V11不能逐件复核全部连线；不独立核定科学真伪。'
    ]
}
(root / folder / 'record.json').write_text(json.dumps(record, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
print(json.dumps({'report_sha256': record['report']['sha256'], 'record_sha256': sha(root / folder / 'record.json'), 'coverage': len(coverage)}, ensure_ascii=False))
