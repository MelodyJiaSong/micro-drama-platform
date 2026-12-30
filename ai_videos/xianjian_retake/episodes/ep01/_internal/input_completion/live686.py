from code import *
p=ui/'lib/continuity.ts'
s=p.read_text('utf8')
edit(p,('  environmentPreview?:{snapshot:string;time:string};\n',''),(s[s.index('.then(async r=>{',s.index('fetch("/api/environment-tree')):s.index('        book.siteError')],'''.then(r=>r.ok?r.json():null).catch(()=>null),
        ]);
        const book = readBook(file.content, path, links?.content);
        book.sites = sites || [];
'''))
p=ui/'components/ProductionCards.tsx';s=p.read_text('utf8')
edit(p,('fetchFile, mediaUrl','mediaUrl'),(' saved={book.environmentPreview?.time}',''),(',snapshot?:string',''),(s[s.index('const request=snapshot'):s.index('fetch("/api/environment-home')],'const request='),('drama,id,snapshot','drama,id'),(',book.environmentPreview?.snapshot',''),('    {book.environmentPreview&&env&&<small>已校验快照 · {book.environmentPreview.time}</small>}\n',''),('!kind || section.kind === kind','kind ? section.kind === kind : section.kind !== "background" || !book.sites?.length'),('    {!kind && !group','    {!kind && !!book.sites?.length && <p><Link to={placeHref(drama)}>场景背景 · {book.sites.length} 个地点 · 按实例和区域查看 →</Link></p>}\n    {!kind && !group'))
edit(ui/'components/EnvironmentLibrary.tsx',('sites,saved','sites'),(';saved?:string',''),('{saved&&<small>已校验快照 · {saved}</small>}',''))
p=ui/'components/AssetLibrary.tsx';s=p.read_text('utf8')
edit(p,('import { useSearchParams }','import { Navigate, useSearchParams }'),(next(l for l in s.splitlines() if '打开场景背景层级主页' in l),'  if(drama==="xianjian_retake"&&category==="背景"&&!q.has("asset")&&!q.has("subject"))return <Navigate replace to={"/drama?"+new URLSearchParams({drama:"ai_videos/"+drama,deck:"library",kind:"background"})}/>;'))
edit('ai_videos/xianjian_retake/README.md',('asset-library?drama=xianjian_retake&category=%E8%83%8C%E6%99%AF)按地点与状态进入唯一主页，每处核对同一地点的','drama?drama=ai_videos%2Fxianjian_retake&deck=library&kind=background)按地点、实例、区域进入机位主页，每处核对所属实例的'))
Path('projects/ai_video_management/apps/api/environment_preview.py').unlink()

