import copy
import hashlib
import json
from pathlib import Path
from PIL import Image

TOPIC=Path(__file__).resolve().parents[2]
ROOT=TOPIC.parents[2]
WORK=TOPIC/'_internal/publishing275'
DEST=TOPIC/'publishing/manual_en'
read=lambda p:json.loads(p.read_text(encoding='utf-8'))
def write(p,v):p.write_text(json.dumps(v,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    package=DEST/'package.json'
    backup=WORK/'package.before.json'
    if not backup.exists():write(backup,read(package))
    kit=copy.deepcopy(read(backup))
    assert kit['video']['sha256']=='9b872c0865d6be0dcdcf2b28f931635ef619a58c44ee94ec9d81142c78c37f88'
    assert sha(ROOT/kit['video']['path'])==kit['video']['sha256']
    for cover in kit['covers']:assert sha(ROOT/cover['path'])==cover['sha256']
    image=DEST/'cover_tiktok.jpg'
    with Image.open(image) as picture:width,height=picture.size
    assert (width,height)==(1080,1920)
    kit['covers'].append({'label':'TikTok 英文竖封面','ratio':'9:16','width':width,'height':height,'path':image.relative_to(ROOT).as_posix(),'filename':image.name,'sha256':sha(image),'generation_source':(DEST/'cover_tiktok.generated.png').relative_to(ROOT).as_posix()})
    youtube=kit['platforms'][0]
    assert youtube['id']=='youtube'
    youtube['steps'][1]='Upload the selected English MP4 to your intended channel in YouTube Studio.'
    tiktok={'id':'tiktok','name':'TikTok','cover_ratio':'9:16',
        'title':'No Stomach Pain, But H. pylori Positive?',
        'description':"No stomach pain, but a positive H. pylori breath test? Follow Lin and Kai inside the stomach to see how the bacteria survive, what a breath test detects, and why treatment and follow-up testing matter.\n\nEducational only; not medical advice. Discuss your own tests and treatment with a qualified healthcare professional. Fictional presenters, visuals and voices include AI-generated content; structures and processes are simplified.",
        'topics':['HPylori','StomachHealth','ScienceExplained','HealthEducation'],'chapters':'',
        'playlist':{'title':'Science Explorations','description':'Visual journeys into the human body and the science behind everyday life. Educational only; not medical advice.'},
        'comment':'Which part would you like to explore next: the mucus barrier, the breath test, or how the medicines work together? General science questions are welcome.',
        'settings':[
            {'label':'Upload destination','value':'TikTok / TikTok Studio — choose your intended account.'},
            {'label':'Video framing','value':'Upload the supplied 16:9 landscape English film. The 9:16 image is a cover, not a cropped replacement video.'},
            {'label':'Cover','value':'Use cover_tiktok.jpg (9:16, 1080 × 1920) if your upload screen supports a custom cover image. Check the profile crop. If only frame selection is available, choose a video frame in that uploader.'},
            {'label':'Caption','value':'Copy the complete TikTok description and hashtags below.'},
            {'label':'Playlist','value':'If creator playlists are available on your account, select or create Science Explorations.'},
            {'label':'AI disclosure','value':'Enable the AI-generated content label for the realistic synthetic presenters and audiovisual scenes. If an automatic label is already applied, check that it is visible.'},
            {'label':'Subtitles / music','value':'English subtitles and mixed music are already in the MP4. Keep the current sound mix and avoid adding duplicate burned-in captions.'},
            {'label':'Visibility / schedule','value':'Review the upload and choose the visibility and posting time yourself. No upload, post or schedule has been performed.'}],
        'steps':['Download the English MP4 and TikTok portrait cover.','Open your preferred TikTok upload screen and select the intended account.','Upload the landscape MP4 and copy the complete TikTok caption and hashtags.','Select the supplied portrait cover where supported, or choose a video frame; check the profile preview.','Review AI disclosure, playlist and audience settings. You decide when to post.']}
    kit.update(name='Explore · Stomach | English YouTube & TikTok publishing kit',account='YouTube / TikTok — choose your intended account',platforms=[youtube,tiktok],
        status_label='英文双平台资料已备 · 待手动发布',video_label='英文视频',
        cover_note='YouTube使用16:9横版，TikTok使用9:16竖版；两张英文封面分别构图。视频保留原16:9画幅。',
        selection={'followup':275,'user_exact_words':'好的，帮我准备英文的publish page，我要cover youtube和tiktok','video_sha256':kit['video']['sha256'],'scope':'用户选用当前英文v3制作YouTube和TikTok手动发布资料；不扩大为实际听辨或独立QC通过。'},
        manual_only=True,published=False,pending_assets=[])
    kit['quality_record']['user_selection']=kit['selection']
    blocks=['ENGLISH YOUTUBE & TIKTOK PUBLISHING KIT','Video: '+kit['video']['filename'],'Video SHA256: '+kit['video']['sha256']]
    for platform in kit['platforms']:
        complete=platform['description']+'\n\n'+' '.join('#'+s for s in platform['topics'])
        block=['','=== '+platform['name'].upper()+' ===','TITLE',platform['title'],'','COMPLETE DESCRIPTION AND HASHTAGS',complete,'','PLAYLIST',platform['playlist']['title'],platform['playlist']['description'],'','FIRST COMMENT',platform['comment'],'','SETTINGS',*[s['label']+': '+s['value'] for s in platform['settings']]]
        if platform.get('tags'):block+=['','TAGS',', '.join(platform['tags'])]
        blocks+=block
        (DEST/f"publish_{platform['id']}.txt").write_text('\n'.join(block)+'\n',encoding='utf-8-sig')
    (DEST/'publish.txt').write_text('\n'.join(blocks)+'\n',encoding='utf-8-sig')
    write(package,kit)
    write(WORK/'selection.json',kit['selection'])
    write(WORK/'platform_sources.json',{'checked':'2026-12-06','tiktok_ai_policy':'https://support.tiktok.com/en/using-tiktok/creating-videos/ai-generated-content','availability':'官方搜索摘录可读取；直接打开帮助页失败。封面能力依上传界面实际选项描述，不承诺所有入口均可上传自定义图片。','youtube_policy_sources':'_internal/english_delivery270/youtube_policy_sources.json'})
    status=read(TOPIC/'production_status.json')
    status['publishing275']={'followup':275,'platforms':['youtube','tiktok'],'package':package.relative_to(ROOT).as_posix(),'video_sha256':kit['video']['sha256'],'manual_only':True,'published':False,'user_selection':'_internal/publishing275/selection.json','qc_records_unchanged':True,'pending_assets':[]}
    if 275 not in status['related_followups']:status['related_followups'].append(275)
    status['active_followup']=None
    status['next']='用户从英文双平台发布页选择YouTube或TikTok，下载对应封面及英文文案后手动上传；实际QC历史保持原结论。'
    write(TOPIC/'production_status.json',status)
    print(kit['page_url'])

if __name__=='__main__':main()
