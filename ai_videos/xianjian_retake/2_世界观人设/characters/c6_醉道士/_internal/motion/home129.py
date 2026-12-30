"""人物卡、表演、技能三个旧入口改为本应用内能从左栏直达的地址。"""
from book import *
import urllib.parse as url
def address(p):return HOST+'/file/'+p.relative_to(ROOT).as_posix()
def urls(p,s):
    def absolute(m):
        href=m.group(1)
        if href.startswith(('http:','https:','#')):return m[0]
        target=(p.parent/url.unquote(href)).resolve()
        assert target.is_relative_to(C) and target.is_file(),target
        return ']('+address(target)+')'
    return re.sub(r'\]\(([^)\s]+)\)',absolute,s)
def update(p,fn):
    original=p.read_bytes()
    old=original.decode('utf-8-sig')
    s=fn(old)
    if s==old:return
    saved=M/'history'/'nav129'/p.relative_to(C)
    if not saved.exists():
        saved.parent.mkdir(exist_ok=True,parents=True)
        with saved.open('xb')as stream:stream.write(original)
    assert p.read_bytes()==original
    textfile(p,s)
    print(p.name,digest(p))
def home():
    role=C/'c6_醉道士.md'
    b=C/'behavior.md'
    skills=C/'skills/README.md'
    lib=HOST+'/asset-library?drama=xianjian_retake&category='+url.quote('角色')+'&subject=c6'
    pack=lib+'&pack=c6_base-01'
    intro='[人物卡与实机对照]('+HOST+'/drama?drama=ai_videos/xianjian_retake&deck=cast&id=c6)'
    entry='[人物库]('+lib+') · [J43 造型包]('+pack+')'
    review=M/'reviews/base129/report.md'
    assert digest(review)=='4def2cc1e33171338b2da50fce7d4d57edc6688f417f1b49adc6759384208058'
    def role_page(s):
        s=urls(role,s.replace(intro,entry))
        if '五项复核原件' not in s:
            s=s.replace('## 连戏','## 造型与声音\n\n'+ref(review,'五项复核原件')+'　·　'+'[整卡]('+address(C.parents[1]/'_internal/asset_library/c6/base-01/card.jpg')+')'+'　·　'+'[开心、悲伤、愤怒]('+address(C.parents[1]/'_internal/asset_library/c6/base-01/expressions.png')+')'+'　·　'+ref(C/'views/c6_醉道士_audio.mp3','登记声样')+'\n\nJ43 的身份和衣着以定妆、正侧背为准。声样里有伴乐与碰响，听语气和音色即可。用作对白前需另行处理。\n\n## 连戏')
        return s
    update(role,role_page)
    update(b,lambda s:urls(b,s).replace('沿用声音选择，与画面选角分开核。未用本地模型转录，未重配音或替换正式登记。','已完成'+ref(review,'独立回听与造型复核')+'。声样用于音色和表演参考，声源同一性未另证。未做 ASR 或重配音。'))
    update(skills,lambda s:urls(skills,s).replace('。头一次见面，目光追酒；最后一次交酒，目光追人。','。头一次见面，目光追酒。最后一次交酒，目光追人。').replace('用出；G539','用出。G539').replace('变化帧；页面','变化帧。页面'))
if __name__=='__main__':home()
