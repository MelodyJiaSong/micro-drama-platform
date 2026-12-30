"""用户授权的720p首场制作；所有供应商操作经RequestLog，不自动重交。"""
import json
import sys
import time
import subprocess
from pathlib import Path
from datetime import datetime

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT))
from tools.service_request import RequestLog
from tools.dreamina_receipt import classify_receipt

TOPIC = ROOT / 'ai_videos/edu_videos/tansuo/t01_inside_a_chip'
OUT = TOPIC / 'renders/seedance_720p/c01'
CAST = TOPIC.parent / '_shared/cast'
CLI = str(Path.home() / 'bin/dreamina.exe')

def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')

def prepare():
    board = json.loads((TOPIC/'storyboard/storyboard.json').read_text(encoding='utf-8'))
    times = json.loads((TOPIC/'audio/preview/timeline.json').read_text(encoding='utf-8'))
    timeline = {s['id']: s for s in times['shots'] if s['scene']=='c01'}
    for shot in board['scenes'][0]['shots']:
        folder = OUT / shot['id'] / 'take01'
        folder.mkdir(parents=True, exist_ok=True)
        if (folder/'submission.json').exists():
            continue
        t = timeline[shot['id']]
        images = [ROOT/shot['image']['path'], CAST/'lin/turnaround.png', CAST/'kai/turnaround.png']
        audio = [CAST/'lin/voice_zh.wav', CAST/'kai/voice_zh.wav']
        prompt = f'''真人写实科普探索影片，16:9，720p，连续动态镜头，总长{t['duration']}秒。场景：暖光书桌。
参考图1提供本镜构图、空间和道具；参考图2是林的身份与服装四视图；参考图3是凯的身份与服装四视图。不要把多视图或分格放进成片。
音频1是林的原人物视频中文原声，只参考她的音色、发音与自然语气；音频2是凯的原人物视频中文原声，只参考他的音色、发音与自然语气。不要复述参考录音内容。林和凯声线分别锁定，不能串音；自然标准普通话，清晰完整，准确口型，无旁白、额外台词、配乐或字幕。
人物：林低发髻，灰色外套黄色条纹，唯一探索表在左腕；凯卷发、深色连帽衫与斜肩带。人物与参考一致，自然表情和微动作。
本镜：{shot['title']}。
动作：{shot['action']}。
摄影：{shot['camera'].split('；')[0]}。自然镜头运动和景深，保持人物、道具、手指、芯片形状连续。
芯片是独立展示样品，不会凭空变形或实际发光。桌旁完整手机保留。若出现蓝白光迹，仅表示教学中的信号示意。所有科学标注后期添加，本次不生成文字或数字。
按下面时间范围依次说完台词；时间用于节奏指导，优先完整、自然、不抢话。未说话的人安静倾听，不同时动嘴：
'''
        for line in t['lines']:
            who = '林（音频1）' if line['speaker']=='林工' else '凯（音频2）'
            prompt += f"{line['start']:.2f}–{line['end']:.2f}秒，{who}：{line['text']}\n"
        prompt += '镜头末尾留自然呼吸与动作余量，不截断词尾。'
        (folder/'prompt.txt').write_text(prompt, encoding='utf-8')
        save(folder/'packet.json', {'scene':'c01','shot':shot['id'],'duration':t['duration'], 'model':'seedance2.5','resolution':'720p','authorization':'用户2026-11-21明确要求现在生成芯片视频，720p，声音以此前人物视频原音为reference。','images':[RequestLog.file(p) for p in images], 'audio':[RequestLog.file(p) for p in audio], 'prompt':prompt, 'qc':'待动态视频检查；不是成片验收'})
    print('Prepared c01: 5 shots, 51 seconds, 720p; original Lin/Kai voice references.')

def run(action, shot):
    folder = OUT/shot/(sys.argv[3] if len(sys.argv)>3 else 'take01')
    packet = json.loads((folder/'packet.json').read_text(encoding='utf-8'))
    if action=='submit':
        hold = TOPIC/'production_hold.json'
        if hold.exists() and json.loads(hold.read_text(encoding='utf-8')).get('active'):
            raise RuntimeError('Production on hold: story/dialogue rebuild follow-up 076. No paid submission.')
        if (folder/'submission.json').exists() or (folder/'submission.pending').exists():
            raise RuntimeError('Existing submission/unknown attempt; do not submit again.')
        args=[CLI,'multimodal2video','--model_version','seedance2.5','--duration',str(packet['duration']),'--ratio','16:9','--video_resolution','720p','--poll','0','--prompt',packet['prompt']]
        for flag, paths in [('--image',packet['images']),('--audio',packet['audio'])]:
            for item in paths:
                args += [flag,str((ROOT/item['path']).resolve())]
        (folder/'submission.pending').write_text(datetime.now().isoformat(),encoding='utf-8')
        result=RequestLog(TOPIC).cli(args,capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=600)
        save(folder/'submission.json',{'stdout':result.stdout,'stderr':result.stderr,'returncode':result.returncode})
        print(result.stdout); print(result.stderr)
    elif action=='query':
        receipt=json.loads(json.loads((folder/'submission.json').read_text(encoding='utf-8'))['stdout'])
        if not classify_receipt(receipt)['should_query']:
            raise RuntimeError(classify_receipt(receipt))
        result=RequestLog(TOPIC).cli([CLI,'query_result','--submit_id',receipt['submit_id']],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=120)
        save(folder/('query_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.json'),{'stdout':result.stdout,'stderr':result.stderr,'returncode':result.returncode})
        print(result.stdout); print(result.stderr)

def collect():
    """Only query existing tasks and download; never submit paid generation."""
    for cycle in range(45):
        states=[]
        for shot in ['s1','s2-1','s2-2','s3-1','s3-2']:
            folder=OUT/shot/('take03' if shot=='s1' else 'take01')
            if not (folder/'submission.json').exists():
                states.append({'shot':shot,'state':'awaiting_submit_receipt'}); continue
            receipt=json.loads(json.loads((folder/'submission.json').read_text(encoding='utf-8'))['stdout'])
            if (folder/'video.mp4').exists():
                states.append({'shot':shot,'state':'downloaded','path':str((folder/'video.mp4').relative_to(ROOT))}); continue
            if not classify_receipt(receipt)['should_query']:
                states.append({'shot':shot,'state':'failed','reason':receipt.get('fail_reason')}); continue
            result=RequestLog(TOPIC).cli([CLI,'query_result','--submit_id',receipt['submit_id']],capture_output=True,text=True,encoding='utf-8',errors='replace',timeout=120)
            data=json.loads(result.stdout)
            save(folder/('query_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.json'),data)
            state={'shot':shot,'state':data.get('gen_status'),'eta':data.get('estimated_remaining_seconds')}
            if data.get('gen_status')=='success':
                videos=(data.get('result_json') or {}).get('videos') or []
                if videos and videos[0].get('video_url'):
                    RequestLog(TOPIC).download('dreamina',videos[0]['video_url'],folder/'video.mp4',timeout=180)
                    probe=subprocess.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(folder/'video.mp4')],capture_output=True,text=True,encoding='utf-8',check=True)
                    save(folder/'media_probe.json',json.loads(probe.stdout))
                    state.update(state='downloaded',path=str((folder/'video.mp4').relative_to(ROOT)))
            states.append(state)
        save(OUT/'status.json',{'updated':datetime.now().isoformat(),'shots':states,'qc':'未完成动态独立审查，候选片'})
        print(json.dumps(states,ensure_ascii=False),flush=True)
        if all(x['state'] in ('downloaded','fail','failed') for x in states): return
        time.sleep(45)

if __name__=='__main__':
    sys.stdout.reconfigure(encoding='utf-8')
    if sys.argv[1]=='prepare': prepare()
    elif sys.argv[1]=='collect': collect()
    else: run(sys.argv[1],sys.argv[2])
