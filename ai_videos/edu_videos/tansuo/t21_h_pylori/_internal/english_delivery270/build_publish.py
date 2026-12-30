import hashlib
import json
import subprocess
from pathlib import Path
from PIL import Image

TOPIC=Path(__file__).resolve().parents[2]
ROOT=TOPIC.parents[3]
WORK=TOPIC/'_internal/english_delivery270'
DEST=TOPIC/'publishing/manual_en'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rel=lambda p:p.relative_to(ROOT).as_posix()

def main():
    candidate=read(WORK/'candidate.json')
    timeline=read(TOPIC/candidate.get('timeline','_internal/english_delivery270/production_timeline.en.json'))
    video=TOPIC/timeline['final']
    assert sha(video)==timeline['final_sha256']
    titles=['A positive test without symptoms','How the stomach wall protects itself','How H. pylori survives',
        'Inflammation, atrophy and other risks','What the breath test detects','Why treatment uses several medicines','Side effects and follow-up testing']
    chapters='\n'.join(f"{int(s['t'])//60:02d}:{int(s['t'])%60:02d} {title}" for s,title in zip(timeline['scenes'],titles,strict=True))
    assert len(timeline['scenes'])==7 and timeline['scenes'][0]['t']==0
    assert all(b['t']-a['t']>=10 for a,b in zip(timeline['scenes'],timeline['scenes'][1:]))
    title='H. pylori Without Symptoms: What a Positive Test Means'
    sources=[
        {'title':'Chinese guideline for H. pylori treatment (2022)','url':'https://csg.cma.org.cn/csg/a/t0pdo0'},
        {'title':'MedlinePlus: H. pylori tests','url':'https://medlineplus.gov/lab-tests/helicobacter-pylori-h-pylori-tests/'},
        {'title':'National Cancer Institute: H. pylori and cancer','url':'https://www.cancer.gov/about-cancer/causes-prevention/risk/infectious-agents/h-pylori-fact-sheet'},
        {'title':'NIDDK: Treatment of peptic ulcers','url':'https://www.niddk.nih.gov/health-information/digestive-diseases/peptic-ulcers-stomach-ulcers/treatment'},
    ]
    description=("A positive H. pylori breath test, even when your stomach feels fine? Follow Lin and Kai inside the stomach to see how the mucus barrier works, how H. pylori survives, and why symptoms alone cannot tell you whether the infection is present.\n\n"
        "We explore chronic and atrophic gastritis, ulcer and cancer risk, what a breath test detects, how combination treatment works, possible side effects, and why follow-up testing matters. The treatment discussion includes the Chinese clinical context; combinations vary between countries and individuals.\n\n"
        "Educational information only. This video is not medical advice. Discuss personal test results, medicines and follow-up testing with a qualified healthcare professional. Do not choose or change treatment based on this video.\n"
        "The fictional presenters, visuals and voices include AI-generated content. Structures, scales and biological processes are simplified for illustration.\n\n"
        'CHAPTERS\n'+chapters+'\n\nSELECTED REFERENCES\n'+'\n'.join(s['title']+'\n'+s['url'] for s in sources))
    settings=[
        {'label':'Upload destination','value':'YouTube Studio — select your intended channel.'},
        {'label':'Video language / format','value':'English / standard 16:9 landscape video.'},
        {'label':'Thumbnail','value':'Upload cover_youtube.jpg, 1280 × 720, composed for 16:9.'},
        {'label':'Playlist','value':'Select or create Science Explorations using the playlist text below.'},
        {'label':'Audience / category','value':'General-audience educational film; not made specifically for children. Category: Education.'},
        {'label':'AI disclosure','value':'Select Yes for AI use / altered or synthetic content. The film includes realistic fictional AI presenters and synthetic audiovisual scenes.'},
        {'label':'Subtitles / sound','value':'English subtitles and mixed music are already in the video. Optional English SRT is supplied for a separate captions track; review it in Studio. Keep the existing dialogue and music mix.'},
        {'label':'Visibility / schedule','value':'Upload as Private for review. Choose the visibility and publishing time yourself; no upload or schedule has been performed.'},
    ]
    steps=['Download the English MP4, 16:9 YouTube thumbnail, and publishing text.',
        'Once the remaining listening checks are accepted, upload the MP4 to your intended channel in YouTube Studio.',
        'Copy the title and complete description, which includes chapters, references and AI-use facts.',
        'Upload the thumbnail; add tags and, if desired, the supplied English SRT.',
        'Choose the playlist, audience and AI-use settings, then review the upload privately.',
        'You choose the final visibility and publish manually.']
    topics=['HPylori','StomachHealth','ScienceExplained']
    platform={'id':'youtube','name':'YouTube','cover_ratio':'16:9','title':title,'description':description,'topics':topics,
        'chapters':chapters,'tags':['H pylori','Helicobacter pylori','H pylori without symptoms','H pylori breath test','stomach lining','gastritis','atrophic gastritis','bismuth','H pylori treatment explained','science explained'],
        'playlist':{'title':'Science Explorations','description':'Visual journeys into the human body and the science behind everyday life. Health-related episodes are educational only and are not medical advice.'},
        'comment':'Which part would you like to explore next: the mucus barrier, the breath test, or how the medicines work together? General science questions are welcome.',
        'settings':settings,'steps':steps}
    cover=DEST/'cover_youtube.jpg'
    with Image.open(cover) as image:width,height=image.size
    assert (width,height)==(1280,720)
    srt=video.with_suffix('.srt')
    page='http://127.0.0.1:5174/publish?path=ai_videos%2Fedu_videos%2Ftansuo%2Ft21_h_pylori&lang=en&platform=youtube'
    preview_folder=candidate['preview'].rsplit('/',1)[0].replace('/','%2F')
    preview='http://127.0.0.1:5174/episode-preview?path=ai_videos%2Fedu_videos%2Ftansuo%2Ft21_h_pylori%2F'+preview_folder+'&lang=en'
    kit={'schema_version':1,'name':'Explore · Stomach | English YouTube publishing kit','version':'English270 · native audio · localized labels',
        'account':'YouTube / choose your intended channel','title':title,'description':description,'topics':topics,
        'video':{'path':rel(video),'filename':'stomach_h_pylori.en.720p.mp4','duration':'6 min 27 sec','duration_seconds':timeline['final_duration'],'resolution':'1280×720 · 30fps','size':f'{video.stat().st_size/1024/1024:.1f} MB','sha256':sha(video)},
        'covers':[{'label':'YouTube 英文封面','ratio':'16:9','width':width,'height':height,'path':rel(cover),'filename':'cover_youtube.jpg','sha256':sha(cover),'generation_source':rel(DEST/'cover_youtube.generated.png')}],
        'platforms':[platform],'settings':settings,'steps':steps,'sources':sources,'chapters':chapters,
        'attachments':[{'label':'下载英文 SRT 字幕','path':rel(srt),'filename':'stomach_h_pylori.en.srt','content':srt.read_text(encoding='utf-8')}],
        'text_file':rel(DEST/'publish.txt'),'page_url':page,'preview_url':preview,'manual_only':True,'published':False,
        'status_label':'英文资料已备 · 声音疑点待实际试听','video_label':'英文候选视频','pending_assets':[],
        'cover_note':'仅为用户指定的YouTube制作16:9英文封面；非TikTok竖封面。',
        'selection':{'followup':270,'user_request':'好的，让我们开始制作英文版把','platform_answer':'YouTube','scope':'制作英文候选与手动发布资料，未确认最终声音或执行上传。'},
        'quality_record':{'source':rel(WORK/'candidate.json'),'actual_listening':'pending_user_actual_feedback','locked':False,'known_audio_note':'V17/V19的bismuth在原始片源远程ASR中有疑点，仍待实际听辨；英文v2逐镜PCM重建音轨，修正旧成片约0.75秒的后期累计偏移，原生表演保留。ASR和波形机检不等同听审。'},
    }
    assert len(title)<=100 and len(description)<5000
    write(DEST/'package.json',kit)
    text='ENGLISH YOUTUBE PUBLISHING KIT\n\nTITLE\n'+title+'\n\nDESCRIPTION AND HASHTAGS\n'+description+'\n\n'+' '.join('#'+x for x in topics)+'\n\nTAGS\n'+', '.join(platform['tags'])+'\n\nPLAYLIST\n'+platform['playlist']['title']+'\n'+platform['playlist']['description']+'\n\nFIRST COMMENT\n'+platform['comment']+'\n\nSETTINGS\n'+'\n'.join(s['label']+': '+s['value'] for s in settings)+'\n'
    (DEST/'publish.txt').write_text(text,encoding='utf-8-sig')
    write(WORK/'youtube_policy_sources.json',{'checked':'2026-12-06','source_type':'official YouTube Help pages read via web tool','thumbnail':'https://support.google.com/youtube/answer/72431?hl=en','ai_disclosure':'https://support.google.com/youtube/answer/14328491?hl=en','chapters':'https://support.google.com/youtube/answer/9884579?hl=en'})
    status=read(TOPIC/'production_status.json')
    status['english270']={'followup':270,'stage':'candidate_pending_listening','platform':'youtube','video':timeline['final'],'sha256':timeline['final_sha256'],'preview_url':preview,'package':rel(DEST/'package.json'),'page_url':page,'cover_review':rel(WORK/'cover_review.md'),'locked':False,'published':False,'new_seedance_calls':0}
    status['active_followup']=270
    if 270 not in status['related_followups']:status['related_followups'].append(270)
    write(TOPIC/'production_status.json',status)
    print(json.dumps({'page_url':page,'preview_url':preview,'video_sha256':sha(video)},ensure_ascii=False))

if __name__=='__main__':main()
