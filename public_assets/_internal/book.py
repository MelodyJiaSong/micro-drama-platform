"""One readable Markdown source, with stable local media links and a standalone chapter per download."""
from hashlib import sha256
from pathlib import Path
import json
import re
from reviews import table as review_table

BASE = Path(__file__).resolve().parent
MASTER = BASE.parent/'README.md'
INDEX = '## 场地索引'
APP = 'http://127.0.0.1:5174/public-assets'


def position(p):
    return '(' + ', '.join(f'{v:g}' for v in p) + ')'


def timecode(ms):
    t=ms//1000
    return f'{t//3600:02}:{t//60%60:02}:{t%60:02}.{ms%1000:03}'


def anchor(item):
    return (item['id']+' '+item['name']).lower().replace(' ','-')


def verified_dependencies(item,audit,coverage,lighting):
    # Only immutable inputs belong in the review identity. Packaging follows review, never the reverse.
    evidence={'id':item['id'],'model':audit['blend_sha256'],'design':audit['design_sha256'],
              'layout':audit['layout_sha256'],'viewer':audit['preview']['sha256'],
              'geometry':audit,'sourceCues':item['refs'],
              'selection':coverage,'lighting':lighting,'plan':item['plan']['sha256'],
              'photos':[v['sha256'] for v in item['views']], 'renders':item['renders'],
              'assembly':item['assembly'],'spaces':item['spaceIndex'],'stateImages':item['stateImages']}
    return sha256(json.dumps(evidence,sort_keys=True).encode()).hexdigest()


def spatial_index(item,folder,page,title):
    graph=item['spaces']
    nodes=graph['nodes']
    root=graph['instance']
    prefix=folder+'instances/'+root+'/'
    instance=page+'&instance='+root
    rows=[title(2,'分层工程与空间树'),'',
        f"从[实例主页]({instance})下载整套资产，在解压后的场地目录打开 [Blender 分层总装]({prefix}{root}.blend)。"
        f"总装通过相对路径引用 [唯一基础模型]({folder}{item['id']}.blend)。单独移动总装会使链接失效。",'',
        f"共 {len(nodes)-2} 个递归子空间。展开集合可查看对应结构。坐标为米制世界坐标，尺寸是本集合和下级构件的几何外缘，"
        "不用于判定室内净空。跨区的连续梁架、台基、共墙等保留在共同上级。提取房间时一并带上需要的上级结构。",'',
        '| 路径 | 类型 | 集合名称 | 东西 × 南北 × 高（米） | 基准机位 | 状态 |',
        '|---|---|---|---|---|---|']
    camera_names={c['id']:c['label'] for c in item['layout']['cameras']}
    def branch(parent,above):
        for k,n in nodes.items():
            if n['parent']!=parent:continue
            label=' / '.join([*above,n['title']])
            url=instance+'&space='+k
            photos='、'.join(f"[{camera_names[c]}]({url}&view={c})" for c in n['cameras'])
            states='、'.join(f"[{s['title']}]({url}&state={ident})" for ident,s in n['states'].items()) if len(n['states'])>1 else '正常'
            ext=' × '.join(f'{n:.2f}' for n in n['placement']['size'])
            rows.append(f"| [{label}]({url}) | {n['kind']} | {n['collections'][0]} | {ext} | {photos or '随上级勘景'} | {states} |")
            branch(k,[*above,n['title']])
    branch(root,[])
    rows.append('')
    for k,n in nodes.items():
        if n.get('note'):rows.append(f"- {n['title']}　{n['note']}")
    rows.append('')
    for state,record in graph['variants'].items():
        k=record['at']
        link=page if k==graph['site'] else instance+('' if k==root else '&space='+k)
        parent=record['inherits']
        scene=graph['scenes'][state]
        rows.extend([title(3,nodes[k]['title']+' · '+record['title']),'',
            f"[切换状态]({link}&state={state})　·　{scene['scene']}　·　继承{nodes[k]['states'][parent]['title']}，"
            f"新增 {scene['added']} 个物件。",'',record['description'],''])
        for cam in record['proofs']:
            previous=next((r for r in item['stateImages'] if r['state']==parent and r['camera']==cam),None)
            before=prefix+'states/'+previous['file'] if previous else folder+'renders/'+next(
                r['file'] for r in item['renders'] if r['kind']=='lighting' and r['key']==cam)
            target=next(r for r in item['stateImages'] if r['state']==state and r['camera']==cam)
            after=prefix+'states/'+target['file']
            rows.extend([f"| {camera_names[cam]} · {nodes[k]['states'][parent]['title']} | {record['title']} |",
                '|---|---|',f"| ![前一状态]({before}) | ![{record['title']}]({after}) |",''])
    return rows


def chapter(item,sources,*,local=False):
    key=item['id']
    spec=item['layout']['structure']
    survey=item['layout']
    model=item['blender']
    audit=model['checks']
    rooms={r['key']:r for r in spec['rooms']}
    folder='' if local else 'background/'+key+'/'
    page=APP+'?id='+key
    instance=page+'&instance='+spec['instance']
    owners={v:k for k,n in item['spaces']['nodes'].items() for v in n['cameras']}
    picture={v['key']:v for v in item['views']}
    rendered={r['key']:folder+'renders/'+r['file'] for r in item['renders'] if r['kind']=='lighting'}
    sections=[r for r in item['renders'] if r['kind']=='plates']
    cameras={c['id']:c for c in survey['cameras']}
    def title(n,text):return '#'*((0 if local else 1)+n)+' '+text
    def url(v):return folder+'views/'+v['file']
    def image(v):return f"![{item['name']} · {v['title']}]({url(v)})"
    def caption(v):
        camera=cameras[v['key']]
        return f"[{v['title']}原图]({url(v)})　{camera['lens']} mm　·　{v['width']} × {v['height']}　[模型实渲]({rendered[v['key']]})"
    def table(vs):
        headings='| '+' | '.join(caption(v) for v in vs)+' |'
        return [headings,'|'+'---|'*len(vs),'| '+' | '.join(image(v) for v in vs)+' |',
                '| '+' | '.join(v['note'].replace('|','／') for v in vs)+' |','']
    lines=[
        title(1,key+' '+item['name']),'',
        f"**{spec['instance']}**　·　v{item['version']}　·　{item['type']}　·　{item['state']}",'',
        item['summary'],'',
        f"[场地详情]({page})　·　[打开实例与工程]({instance})　·　[轻量 GLB]({folder}{model['preview']['file']})　·　[三维总览]({instance}&scout=overview)　·　[揭开屋顶]({instance}&scout=cut)",'',
        title(2,'空间与通路'),'',
        item['intent'],'',item['scale']+' '+survey['origin'],'',item['route'],'',
        f"![{item['name']} · 通行路径、门洞与人体比例]({folder}{item['plan']['file']})",'',
        '**Blender 揭顶图**　由本版工程隐藏可拆屋面并补光后渲染。图像按场地长边排布，方位和尺度见上方平面图。','',
        *[part for r in sections for part in (f"![{item['name']} · {'揭顶' if r['key']!='west' else '室内高位实渲'} · {r['title']}]({folder}renders/{r['file']})",'',
           ('揭顶实渲' if r['key']!='west' else '室内高位实渲，保留屋顶')+'　·　'+r['title'],'')],
        '| 相邻区域 | 连接处 | 开口净宽 × 净高 | 中心坐标（米） |',
        '|---|---|---|---|',
        *[f"| {rooms[g['fromRoom']]['name']} ↔ {rooms[g['toRoom']]['name']} | {g['name']} | {g['width']:g} × {g['height']:g} m | {position(g['xyz'])} |"
          for g in spec['links']],'',
        title(2,'分区与多角度原图'),'',
        '每张写实原图旁的「模型实渲」来自相应的 Blender 相机。焦距、坐标和遮挡以工程为准。','',
    ]
    # Show the two sides of the same threshold before the technical drawing.
    exterior=next(r for r in spec['rooms'] if r['kind']=='outdoor')
    interior=next(r for r in spec['rooms'] if r['kind']=='indoor')
    def select(room,preferred):
        return next((v for v in preferred if v in room['views']),room['views'][0])
    lead=[select(exterior,['front','outside','south']), select(interior,['front','inside','counter'])]
    if survey.get('districts'):
        names=[i for d in survey['districts'] for i in d['rooms']]
        if set(names)!=set(rooms) or len(names)!=len(set(names)):
            raise ValueError('Incomplete districts '+key)
        # The model owns the polyline and elevation; only the probe counts come from the audit.
        schedule=[
            '**总图分区**','',
            *['- '+d['name']+'　'+ '、'.join(rooms[k]['name'] for k in d['rooms']) for d in survey['districts']],'',
            '| 路线 | 长度 | 起点 → 终点标高 | 最高点 | 路径采样 |','|---|---:|---:|---:|---:|']
        routes=[('主路',survey['path'],model['access'])]
        audited={r['name']:r for r in audit['branches']}
        routes.extend((v['name'],v['path'],audited[v['name']]) for v in spec['branches'])
        for label,points,checks in routes:
            schedule.append(f"| {label} | {checks['length_m']:.2f} m | {points[0][2]:.2f} → {points[-1][2]:.2f} m | "
                            f"{max(p[2] for p in points):.2f} m | {checks['n']} |")
        schedule+=['','图中各层叠合。标高取通行面，支路按各自起点计距，重叠路段不累加。开口栏记录模型中实际抽检的净空。','']
        lines[16:16]=schedule
    lines[8:8]=table([picture[k] for k in lead])+spatial_index(item,folder,page,title)
    for room in spec['rooms']:
        vs=[picture[k] for k in room['views'] if k not in lead]
        lines.extend([title(3,room['name']),'',room['features'],''])
        # A single odd photograph leads the spread. Keep it full width.
        if len(vs)%2:
            v=vs.pop(0)
            lines.extend([image(v),'',caption(v),'',v['note'],''])
        for j in range(0,len(vs),2):
            lines.extend(table(vs[j:j+2]))
    path=model['access']
    def heights(r):
        high='≥ ' if r['lowest_free_height_m']>=r['height_cap_m'] else ''
        return high+format(r['lowest_free_height_m'],'.3f')
    branch_lines=[
        '| 通行线路 | 长度 m | 采样点 | 最大相邻高差 m | 最小净高 m |',
        '|---|---:|---:|---:|---:|',
        *[f"| {r.get('name','主路')} | {r['length_m']:.2f} | {r['n']:,} | {r['highest_step_m']:.3f} | {heights(r)} |"
          for r in [path,*audit['branches']]],'']
    obstacles={c['id']:c for c in model['cameras'] if not c['aim_clear']}
    sightlines=[f"- [{c['label']} · 对照实渲]({rendered[c['id']]})　距镜头 {obstacles[c['id']]['hit_m']:.2f} m "
               f"先遇到「{obstacles[c['id']]['first_hit']}」，构图目标在 {obstacles[c['id']]['aim_distance']:.2f} m。"
               for c in survey['cameras'] if c['id'] in obstacles]
    lines.extend([title(2,'拍摄与改建'),'',
        '**材质与光线**　'+item['look']+'。'+item['light'],'',
        '**换机位时保留**','',*['- '+a for a in item['anchors']],'',
        '**接景与转身**','',*['- '+p['name']+' '+position(p['xyz'])+'　'+p['note'] for p in survey['ports']],'',
        f"按 {path['test_width_m']:g} m 宽、{path['test_height_m']:g} m 高的静态包络检查。主路长 {path['length_m']:g} m，检查 {path['n']} 处。"
        f"另验 {len(audit['branches'])} 条支路、{len(audit['openings'])} 处开口和 {len(audit['turns'])} 处转身位。",'',
        *branch_lines,
        '　·　'.join(f"{t['name']} Ø{t['diameter_m']:g} m" for t in audit['turns']),'',
        '| 机位 | 焦距 | 相机坐标 | 目标坐标 | 三维勘景 |',
        '|---|---:|---|---|---|',
        *[f"| [{c['label']}]({instance}&space={owners[c['id']]}&view={c['id']}) | {c['lens']} mm | {position(c['eye'])} | {position(c['target'])} | [定位]({instance}&space={owners[c['id']]}&scout={c['id']}) |"
          for c in survey['cameras']],'',
        *(['**视线提示**　镜头中心先经过下列物体。若需拍摄其后方，移动机位后重新核对遮挡。','',*sightlines,''] if sightlines else []),
        '工程单位为米，+X 向东，+Y 向北，+Z 向上。揭顶时隐藏「'+'」「'.join(spec['cutaway'])+'」。','',
        *(['在大纲视图打开「'+survey['scaleGuide']['collection']+'」左侧的可见性开关，可移动 1.70 m 的比例替身。蓝框标示净空断面，绿色线条对应实测路线。该集合不参与渲染。',''] if survey.get('scaleGuide') else []),
        *['- '+a for a in spec['notes']],'',
        '**跨剧改造**','',*['- '+a for a in item['adapt']],'',
        '**使用边界**　'+item['limits']+' '+item['avoid'],'',
        title(2,'取材与核对'),'',
        item['observation'],'',
        '下列位置以本机《指环王》各分片的起点计时。模型属于新设计，片中看不见的区域按上面的空间与通路补齐。','',
        *[f"- 第 {r['disc'][1]} 部 · CD {r['disc'][3:]}　{timecode(r['ms'])}　{r['note']}" for r in item['refs']],'',
        *([f"- [{sources[k][0]}]({sources[k][1]})　{sources[k][2]}" for k in item['sources']] if survey.get('districts') else
          ['　·　'.join(f'[{sources[k][0]}]({sources[k][1]})' for k in item['sources'])]),'',
        '**版本核对**　'+item.get('reviewLabel','模型、通行、机位及图组已完成技术检查，独立审查待完成。'),
        *review_table(item,page),
        ''])
    if local:
        lines.extend(['[米制坐标与路径]('+key+'_layout.json)　·　[文件校验表](SHA256SUMS.txt)','',
                      '请解压后从此文件打开相对链接。原图为写实环境设计参考。实际动作与逐镜背景在具体剧集另验。',''])
    else:
        lines.extend(['[返回场地索引](#场地索引)',''])
    return '\n'.join(lines).rstrip()+'\n'


def measurements(items):
    def records(a):
        return [a['blender']['access'],*a['blender']['checks']['branches']]
    def total(key):
        return sum(len(a['blender']['checks'][key]) for a in items)
    count=sum(line['n'] for a in items for line in records(a))
    scopes=sum(1+len(a['layout']['structure']['rooms']) for a in items)
    reviewed=sum(bool((a.get('assessment') or {}).get('complete')) for a in items)
    rows=['## 通行实测与验收','',
          f"在 {len(items)} 处场地检查 {total('openings')} 处开口、{total('turns')} 处转身位。"
          f"沿主路和 {total('branches')} 条支路共采样 {count:,} 次。点击场地查看空间，点击机位数核对模型实渲。",'',
          '| 场地 | 实例版本 | 主路 m | 支路数 | 开口数 | 转身位 | 机位数 | 独立终审 |',
          '|---|---|---:|---:|---:|---:|---:|---|']
    for a in items:
        spec=a['layout']['structure']
        tests=a['blender']['checks']
        state='通过' if (a.get('assessment') or {}).get('complete') else '待完成'
        page=APP+'?id='+a['id']
        rows.append(f"| [{a['name']} · {a['id']}]({page}) | [{spec['instance']} · v{a['version']}]({page}&instance={spec['instance']}) | "
                    f"{a['blender']['access']['length_m']:.2f} | {len(tests['branches'])} | {len(tests['openings'])} | "
                    f"{len(tests['turns'])} | [{len(a['views'])}]({page}&render=lighting.front) | {state} |")
    rows.extend(['',
        '沿每条线路按不超过 0.12 m 的间隔采样。每次检查中线和两侧各 0.30 m 处的支撑与净高，并检查宽 0.60 m、高 1.90 m 范围内的障碍。表内相邻高差取中线上相邻两点的落脚高度差。净高达到探测上限时以 ≥ 表示。多条路线可共用路段。','',
        '表内只计入标出的开口和线路。完整门扇行程、搬运长物、双人错身、骑乘和动作表演需在选景后按具体调度复测。','',
        f"共 {scopes} 个审查范围，包含整场实例与各分区。独立整体终审已通过 {reviewed} / {len(items)} 处。只采用与当前版本一致的记录。"
        '各场地章节末尾列出八项状态，权重见[制作与验收指南](#制作与验收指南)。',''])
    return '\n'.join(rows)


def handbook(items,sources):
    body=MASTER.read_text(encoding='utf8')
    if body.count(INDEX)!=1:
        raise ValueError('Missing or duplicate public library index')
    intro,rest=body.split(INDEX)
    guide='## 制作与验收指南'
    if body.count(guide)!=1:raise ValueError('Missing handbook instructions')
    location=intro if guide in intro else rest
    guide_body=guide+'\n\n'+location.split(guide)[1].strip()
    lead=intro.split(guide)[0].rstrip()
    ncity=sum(a['category']=='旗舰建筑群' for a in items)
    total_lights=sum(r['kind']=='lighting' for a in items for r in a['renders'])
    total_cuts=sum(r['kind']=='plates' for a in items for r in a['renders'])
    listing=[INDEX,'',
        *([f"**旗舰建筑群 {ncity} 组　·　独立场地 {len(items)-ncity} 处**",''] if ncity else []),
        f"共 {len(items)} 处场地、{sum(len(a['layout']['structure']['rooms']) for a in items)} 个分区，"
        f"{sum(len(a['spaces']['nodes'])-2 for a in items)} 个子空间、{len(items)} 份分层 Blender 总装、{sum(len(a['views']) for a in items)} 张高清设计图。", '',
        f"每个机位均附模型实渲，共 {total_lights} 张（1920 × 1080）。另有 {total_cuts} 张揭顶与室内结构附图、{sum(len(a['stateImages']) for a in items)} 张状态实渲。",'',
        '| 地点 | 取材与类型 | 实例与版本 | 区域 | 原图 | 工程 |',
        '|---|---|---|---|---:|---|']
    for a in items:
        spec=a['layout']['structure']
        areas='、'.join(d['name'] for d in a['layout'].get('districts',[])) or '、'.join(r['name'] for r in spec['rooms'])
        listing.append(f"| [{a['name']}](#{anchor(a)}) | {a['type']} | {spec['instance']} · v{a['version']} | {areas} | {len(a['views'])} | "
                       f"[分层总装](background/{a['id']}/instances/{spec['instance']}/{spec['instance']}.blend) |")
    return (lead+'\n\n'+'\n'.join(listing)+'\n\n'+'\n'.join(chapter(a,sources) for a in items)+'\n'+measurements(items)+'\n'+guide_body+'\n').encode('utf8')


def verify_links(body,entries):
    text=body.decode('utf8')
    targets=re.findall(r'\]\(([^)]+)\)',text)
    anchors={line[3:].lower().replace(' ','-') for line in text.splitlines() if line.startswith('## ')}
    for ref in targets:
        if ref.startswith(('https://','http://127.0.0.1:5174/')):continue
        if ref.startswith('#') and ref[1:] in anchors:continue
        if ref not in entries and ref!='SHA256SUMS.txt':
            raise ValueError('Broken Markdown target '+ref)
    for name in entries:
        if name.endswith(('.png','.jpg','.svg','.blend','.glb')) and name not in targets:
            raise ValueError('Missing from handbook '+name)
