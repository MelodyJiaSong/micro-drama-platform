from code import *
edit(ui/'lib/continuity.ts',('  siteError?:boolean;', '  siteError?:boolean;\n  preview?:{snapshot:string;time:string};'),('''            .then(r=>r.ok?r.json():null).catch(()=>null),''','''            .then(async r=>{
              if(r.ok)return {sites:await r.json()};
              if(r.status!==404)return null;
              const file=await fetchFile(path+"/_internal/environment_preview/index.json").catch(()=>null);
              return file?JSON.parse(file.content):{sites:[]};
            }).catch(()=>null),'''),('book.sites = sites || [];','book.sites = sites?.sites || [];\n        if(sites?.snapshot)book.preview={snapshot:sites.snapshot,time:sites.time};'))
p=ui/'components/ProductionCards.tsx'
edit(p,('import { mediaUrl }','import { fetchFile, mediaUrl }'),('drama={drama} sites={book.sites}', 'drama={drama} sites={book.sites} saved={book.preview?.time}'),('function useEnvironment(drama:string,id?:string)', 'function useEnvironment(drama:string,id?:string,snapshot?:string)'),('''    fetch("/api/environment-home?"+new URLSearchParams({drama:drama.split("/").at(-1)!,card:id}),{signal:abort.signal})
      .then(r=>r.ok?r.json():null)''','''    const request=snapshot
      ? fetchFile(drama+"/_internal/environment_preview/"+id+".json").then(f=>{
          const data=JSON.parse(f.content);
          return data.snapshot===snapshot?data:null;
        })
      : fetch("/api/environment-home?"+new URLSearchParams({drama:drama.split("/").at(-1)!,card:id}),{signal:abort.signal})
        .then(r=>r.ok?r.json():null);
    request'''),('  },[drama,id]);','  },[drama,id,snapshot]);'),('g.cards.includes(card))?card.id:undefined);','g.cards.includes(card))?card.id:undefined,book.preview?.snapshot);'),('    {place&&state&&area&&<nav>', '    {book.preview&&env&&<small>已校验快照 · {book.preview.time}</small>}\n    {place&&state&&area&&<nav>'))
edit(ui/'components/EnvironmentLibrary.tsx',('{drama,sites}:{drama:string;sites:Site[]}', '{drama,sites,saved}:{drama:string;sites:Site[];saved?:string}'),('    <Progress list={selected}/>','    <Progress list={selected}/>{saved&&<small>已校验快照 · {saved}</small>}'))
edit(ui/'components/AssetLibrary.tsx',('  if(!data)return', '''  if(!data&&error&&drama&&category==="背景"&&!q.has("asset"))return <a href={"/drama?"+new URLSearchParams({drama:"ai_videos/"+drama,deck:"library",kind:"background"})}>打开场景背景层级主页</a>;
  if(!data)return'''))

