const fs=require('node:fs'),path=require('node:path')
const {marked}=require(path.resolve('projects/ai_video_management/apps/ui/node_modules/marked'))
const katex=require(path.resolve('projects/ai_video_management/apps/ui/node_modules/katex'))
const file=f=>path.join(__dirname,f)
const list=[['../../专家教程.md','index.html','专家教程'],['lab.md','lab.html','动手实验'],['../../教学影片设计.md','film.html','影片设计']].filter(([f])=>fs.existsSync(file(f)))
const template=fs.readFileSync(file('reader.html'),'utf8')
for(const [input,out,title] of list){
 let src=fs.readFileSync(file(input),'utf8').replace(/^---[\s\S]*?\n---\s*/,'')
 src=src.replaceAll('./_internal/v6/lab.html','lab.html')
 if(out==='index.html')fs.writeFileSync(file('tutorial.md'),src)
 if(out==='index.html')src=src.replace('### 9.2 ', '<div id="matrix-demo"></div>\n\n### 9.2 ')
 let toc=[]
 let maths=[]
 src=src.replace(/```[\s\S]*?```|`[^`\n]*`|\$\$([\s\S]+?)\$\$|\$([^$\n]+?)\$/g,(whole,block,inline)=>{
  if(!block&&!inline)return whole
  let formula=(block||inline).trim().replace(/\\text\{[^{}]*\}|[\u4e00-\u9fff]+/g,m=>m.startsWith('\\')?m:'\\text{'+m+'}')
  let math=katex.renderToString(formula,{output:'mathml',displayMode:!!block,throwOnError:true})
  maths.push(math)
  return 'MATHPLACEHOLDER'+(maths.length-1)+'END'
 })
 let body=marked.parse(src).replace(/MATHPLACEHOLDER(\d+)END/g,(_,id)=>maths[+id]).replace(/<h2>(.*?)<\/h2>/g,(_,h)=>{
  let id='s'+toc.length
  toc.push('<a href="#'+id+'">'+h.replace(/<[^>]+>/g,'')+'</a>')
  return '<h2 id="'+id+'">'+h+'</h2>'
 }).replaceAll('<table>','<div class="scroll"><table>').replaceAll('</table>','</table></div>')
 let tabs=list.map(([,link,t])=>'<a '+(t===title?'class="current" ':'')+'href="'+link+'">'+t+'</a>').join('')
 let next=list[(list.findIndex(x=>x[2]===title)+1)%list.length]
 fs.writeFileSync(file(out),template.replace('TITLE',title).replace('TABS',tabs).replace('TOC',toc.join('')).replace('NEXT','<a href="'+next[1]+'">'+next[2]+' →</a>').replace('BODY',()=>body))
}
