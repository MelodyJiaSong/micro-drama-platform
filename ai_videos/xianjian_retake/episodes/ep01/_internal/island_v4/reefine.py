from scout import *
src=I/'reedcompile.py'
def revise(f,repl):
 s=f.read_text('utf-8-sig')
 for x,y in repl.items():
  if y in s:continue
  assert x in s,x
  s=s.replace(x,y)
 f.write_text(s,'utf-8')
revise(src,{
"所有远景只呈现地貌，未到近前不显出石武士。":"只出现本段明确提到的石武士，远望时隔水雾辨认轮廓，细节随靠近变清晰，已碎的不再出现。",
"'赵灵儿为蓝白长衣的成年姑娘，脸看近照，蓝色外衫长及膝下，白衣长袖高领，衣冠齐全。'+('用紧脸特写，衣服不入画。'if s<=39 else '')":"'赵灵儿为成年姑娘，脸看近照。'+('此时只穿完整高领白衣，树桩蓝衫与花簪都不在身上。只取眼眉或紧脸特写。'if s<=39 else '蓝色外衫长及膝下，白衣长袖高领，花簪已经戴好。')",
"assert sha(f) in (sha(W/'before'/f.name),sha(W/'stage'/f.name))":"assert sha(f) in (sha(W/'before'/f.name),sha(W/'stage'/f.name),sha(W/'round1'/f.name))",
"if f.exists()and not(W/'before'/rel(f)).exists():":"if f.exists() and (W/'round1'/pp.name).exists():continue\n  if f.exists()and not(W/'before'/rel(f)).exists():"
})
revise(I/'reedtail.py',{
"他慌忙":"他慌忙",
"想起婶婶又迟疑，最后只向左侧树桩挪一步捧起折好的靛蓝白花外衫":"他想问路又怕冒犯，听见水响远去，以为唯一能指路的人就要离开。慌乱中只想让对方停下来，一时糊涂伸手拿起折好的靛蓝白花外衫",
"到门口她停步侧耳听动静":"先从桥上给出远处海面两根高耸的白色海门石柱，向内跟到狭小灰墙月门，门边嵌着与莲池白石观音相同的合掌浮雕和一碟香灰。到门口她停步侧耳听动静",
"他听到姥姥，回指来路，误以为是观音。她摇头，小声解释":"他听到姥姥，望着浮雕以为她说的是一路见到的观音，正要行礼求拜。她赶紧摆手拦下，指一指门内长辈居处，小声解释",
"她看一眼通向室外的石窗，流露向往，又转回看他":"她走到石窗边，指向远处岛外海面。顺她手势反打两根高耸白柱夹着一线远海，正是过桥时看过的出岛海门。说这道门是指海上岛界。她向往地看着海门外的船帆，又转回看他",
"她向往地望了望石窗。":"她指给他看窗外远海上的出岛海门。",
"他误以为是观音。":"看着相同的浮雕误会，想拜观音。",
"她想了想，又把五丈改成十丈。":"她想了想，又把五丈改成十丈。",
"青年背对她答应后沿石路向左走远，一直不回头。":"青年背对她答应，沿石路向左快步走远，一直不回头。前景树干掩切至远景表达时间流逝。",
"沿来路折返。":"借桃枝掩切省略回程，折返。",
"只有这一次显出石路。":"只有这一次显出石路。桃枝外远远露出海上两根高耸的天然白石门柱，门外是一线远海。"
})
revise(I/'reedcheck.py',{
"images={};packets={};texts=[];problems=[]":"images={};packets={};texts=[];problems=[];seen_subs=[];events=[]",
"texts.append(sp.filled":"unique=[]\n for txt in subs:\n  if any(txt in a for a in seen_subs):continue\n  seen_subs.append(txt);unique.append(txt);events.append([k,txt])\n subs=unique\n texts.append(sp.filled",
"brief=preamble+":"wr(W/'subtitle_once.json',events)\nbrief=preamble+"
})
W=I/'island_release'
if not (W/'round1').exists():
 shutil.copytree(W/'stage',W/'round1')
for p in [E/'filming.json',E/'prompts.json',E/'_internal/reference_use.json']:
 assert sha(p)==sha(W/'round1'/p.name),p
print('updated sources')
