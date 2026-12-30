from pathlib import Path
import textwrap
p=Path('projects/ai_video_management/apps')
api=p/'api';ui=p/'ui/src'
def edit(path,before,after):
 s=path.read_text('utf8');assert s.count(before)==1,before;path.write_text(s.replace(before,after),'utf8')
f=api/'scene_review_page.py'
s=f.read_text('utf8')
i=s.index('def shot_inputs(');j=s.index('        link = read(binding)',i);k=s.index("            counts =",j);m=s.index('        if not cards:',k)
validator=textwrap.indent(textwrap.dedent(s[j:k]),'    ').replace('    cards, links = [], []','    rows = []').replace("        refs = group['inputs']", """        refs = group['inputs']""")
validator+="""
        for shot, item in zip(shots, members):
            if item['chapter'] != s.key[-1]:
                continue
            if link.get('requireSpatialInputs'):
                spatial_inputs(group, shot, text, source.parent)
            rows.append(dict(shot=item['shot'].upper(), title=item['title'].split(' · ')[-1],
                             group=group['id'], seconds=group['seconds'], shared=len(shots),
                             prompt=text, inputs=refs, start=item['t'], end=item['end'],
                             calibration=[shot['overhead'], *group['space']['localReferences']]
                             if link.get('requireSpatialInputs') else []))
    if not rows:
        raise ValueError('未找到本场')
    return dict(title=data.get('title', s.key[-1]), model=plan['model'], format=plan['format'],
                version=link['sha256'], shots=rows, video=data['video'])


"""
a=s[k:m];a=a[:a.index('            for shot, item')]+textwrap.dedent(a[a.index('                num ='):]).replace('xxx','xxx')
a=a[:a.index('num =')]+textwrap.indent(a[a.index('num ='):],'            ')
a=a.replace("item['shot'].upper()","row['shot']").replace("item['t'], item['end']","row['start'], row['end']").replace("data['video']","plan['video']").replace("len(shots)","row[\"shared\"]").replace("group['seconds']","row['seconds']").replace("item['title'].split(' · ')[-1]","row['title']")
a=a[:a.index("            if link.get")]+"""            if row['calibration']:
                inputs, guides = spatial_cards(refs, row['calibration'])
            else:
                inputs, guides = assets(refs, filenames=True), ''
"""+a[a.index('            cards.append'):]
s=s[:i]+"""def input_plan(s: Scene) -> Data:
    binding = s.folder / 'shot_inputs.json'
"""+validator+s[i:j]+"""        plan = input_plan(s)
        cards, links = [], []
        for row in plan['shots']:
            refs, text = row['inputs'], row['prompt']
"""+a+s[m:]
s=s.replace('folder) -> tuple[str, str]:','folder) -> None:').replace('    inputs = assets(main, filenames=True, spatial=True)',"""

def spatial_cards(refs, local_refs):
    inputs = assets(refs[:3], filenames=True, spatial=True)""")
f.write_text(s,'utf8')
f=api/'routes/video_review__route.py'
edit(f,'router = APIRouter()',"""router = APIRouter()


@router.get('/api/seedance-inputs')
def seedance_inputs(scene: str = ''):
    from apps.api.scene_review_page import input_plan

    root = review.ROOT / 'ai_videos'
    choices = []
    for file in sorted(root.glob('*/episodes/*/_internal/scene_reviews/s*/shot_inputs.json')):
        drama, _, episode, _, _, key, _ = file.relative_to(root).parts
        choices.append('/'.join([drama, episode, key]))
    selected = scene or next(iter(choices), '')
    result = dict(scenes=choices, scene=selected)
    if not selected:
        return result
    if selected not in choices:
        raise HTTPException(404, '未登记该场输入')
    try:
        plan = input_plan(scene_review.Scene(*selected.split('/')))
        plan.pop('video')
        for row in plan['shots']:
            for key in ('calibration', 'start', 'end'):
                row.pop(key)
        return dict(**result, **plan)
    except (KeyError, TypeError, ValueError, OSError, IndexError):
        return dict(**result, error='逐镜输入缺失或版本已变化，请重新核对本场提示词和参考原件。')


""")
edit(ui/'App.tsx','const Reader = lazy', 'const SeedanceInputsPage = lazy(() => import("./components/SeedanceInputsPage"));\nconst Reader = lazy')
edit(ui/'App.tsx','          <Route path="/publisher"', '          <Route path="/seedance-inputs" element={<SeedanceInputsPage />} />\n          <Route path="/publisher"')
edit(ui/'components/Sidebar.tsx','home: "/", publisher:', 'home: "/", seedance: "/seedance-inputs", publisher:')
edit(ui/'components/Sidebar.tsx','        <button type="button" className="sidebar-nav-link" onClick={() => window.location.assign("/video-review")}>','''        <button type="button" className="sidebar-nav-link" aria-current={location.pathname === toolbar.seedance ? "page" : undefined} onClick={() => navigate(toolbar.seedance)}>
          Seedance 输入
        </button>
        <button type="button" className="sidebar-nav-link" onClick={() => window.location.assign("/video-review")}>''')
