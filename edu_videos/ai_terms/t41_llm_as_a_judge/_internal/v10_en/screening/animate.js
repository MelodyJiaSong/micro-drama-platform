function present(s){
 motion=()=>{}
 let [kind,body,note]=s.board
 if(kind==='F'){
  const fields=body.split('|')
  $('plot').innerHTML='<div class="flow">'+[0,1,2,3].map(i=>'<section class="ink" data-at="'+i*.182+'"><small>0'+(i+1)+'</small><strong>'+fields[2*i]+'</strong><span>'+fields[2*i+1]+'</span></section>').join('')+'</div>'
 }else if(kind==='X'){
  $('plot').innerHTML=svg(txt(227,32,'FIRST',M,19,'middle')+txt(693,32,'SECOND',M,19,'middle')+[0,1].map(i=>'<g id="entry'+i+'">'+rect(20,84,415,86,K,10)+txt(225,137,i?'Candidate Y':'Candidate X',i?G:B,32,'middle')+'</g>').join('')+'<text id="who" x="225" y="220" text-anchor="middle" style="fill:'+O+';font-size:25px"></text>')
  motion=u=>{const a=clamp((u-.38)*3.8);for(let i=0;i<2;i++)$('entry'+i).setAttribute('transform','translate('+((i?1-a:a)*465)+' '+(i?-1:1)*Math.min(1,Math.sin(a*Math.PI)*5)*49+')');$('who').textContent=u<.18?'':a===0?'X wins':a===1?'Y wins':''}
 }else $('plot').innerHTML=({T:table,C:cards,R:rows,B:bars})[kind](body)
 $('note').innerHTML='<span>'+note+'</span>'
}
