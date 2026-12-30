const lab=/*LAB*/
const openStep=$('inspect')
function showIO(){
 if(last<25)return
 audio.pause()
 let step=lab[last-25]
 $('stepTitle').textContent=step.name
 $('source').textContent=JSON.stringify(step.input,null,2)
 $('result').textContent=JSON.stringify(step.output,null,2)
 $('rationale').textContent=step.takeaway
 $('io').showModal()
 $('io').scrollTop=0
}
openStep.onclick=showIO
$('closeIO').onclick=()=>$('io').close()
$('io').onkeydown=e=>e.stopPropagation()
