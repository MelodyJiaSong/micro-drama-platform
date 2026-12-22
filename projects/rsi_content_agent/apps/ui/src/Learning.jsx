import React, {useEffect, useRef, useState} from 'react';
import './learning.css';

const states={hypothesis:'待验证',experimenting:'实验中',supported:'有偏好支持',adopted:'已采纳',challenged:'有反证',retired:'已退役'};
const votes={a:'更喜欢 A',b:'更喜欢 B',both:'都喜欢',neither:'都不喜欢',unsure:'无法判断'};
const metrics={ctr:'点击率',retention3:'三秒留存率',completion:'完播率',share:'分享率',save:'收藏率',subscribe:'订阅转化率'};
const date=v=>new Date(typeof v==='number'?v*1000:v).toLocaleString('zh-CN',{timeZone:'Asia/Shanghai',hour12:false});
const tabs=['匿名对照','研究与反馈','假设与版本','选择记录','观众数据'];

function Pair({pair,send,busy}){
  const [note,setNote]=useState('');
  return <article className="panel learn-pair">
    <div className="eyebrow">{pair.holdout?'新题验证':'研究提案'} · {date(pair.created)}</div>
    <h2>{pair.goal}</h2>
    <div className="learn-grid">{['a','b'].map(k=><div className="learn-option" key={k}><span>{k.toUpperCase()}</span><p>{pair[k]}</p></div>)}</div>
    <p className="muted">只选你更想继续看的方向。顺序已随机，提交后揭示方法。偏好不代表事实核验。</p>
    <input aria-label="选择理由" placeholder="哪一点打动了你？可以不填" maxLength={1200} value={note} onChange={e=>setNote(e.target.value)}/>
    <div className="actions">{Object.entries(votes).map(([choice,label])=><button disabled={busy} className={choice.length===1?'primary':''} key={choice} onClick={()=>send('/pairs/'+pair.id+'/vote',{choice,note},'选择已记录，可在「选择记录」查看两种方法')}>{label}</button>)}</div>
  </article>
}

function Audience({result,send,busy}){
  return <>
    <section className="panel"><h2>记录真实发布表现</h2><p className="muted">手动录入，来源和统计窗口必须可查。发布渠道、封面和发布时间都可能影响结果。这里的数值不会增加偏好票。</p>
      {!result.closed.length?<p className="learn-empty">完成一次盲选后可关联发布版本。</p>:<form onSubmit={async e=>{
        e.preventDefault();const form=e.currentTarget, entries=Object.fromEntries(new FormData(form));
        const {source,window,side,views,note,pair}=entries;
        const values=Object.fromEntries(Object.keys(metrics).filter(k=>entries[k]!=='').map(k=>[k,Number(entries[k])]));
        if(await send('/pairs/'+pair+'/audience',{source,window,side,views:Number(views),average_seconds:entries.seconds?Number(entries.seconds):null,note,metrics:values},'已保存观众数据'))form.reset();
      }}>
        <label>实验<select name="pair">{result.closed.map(p=><option key={p.id} value={p.id}>{p.goal.slice(0,48)} · {p.id}</option>)}</select></label>
        <div className="learn-grid"><label>发布版本<select name="side"><option value="a">A</option><option value="b">B</option></select></label><label>播放量<input type="number" name="views" min="0" required/></label>
        <label>作品链接或平台编号<input name="source" required/></label><label>统计窗口<input name="window" placeholder="上线后 24 小时" required/></label>
        {Object.entries(metrics).map(([key,label])=><label key={key}>{label} %<input name={key} type="number" min="0" max="100" step="any" placeholder="未测留空"/></label>)}</div>
        <label>平均观看时长（秒）<input name="seconds" type="number" step="any" min="0" placeholder="未测留空"/></label>
        <label>评论反馈与备注<input name="note" placeholder="封面、时间、自然流量或投放差异"/></label>
        <button className="primary" disabled={busy}>保存观众数据</button>
      </form>}
    </section>
    {result.audience.map(r=><section className="panel" key={r.id}><h3>{r.source} · {r.side.toUpperCase()}</h3><p>{r.window} · {r.views} 次播放 · {r.pair}</p><p>{Object.entries(r.metrics).map(([k,v])=>metrics[k]+' '+v+'%').join(' · ')}</p>{r.average_seconds!=null&&<p>平均观看 {r.average_seconds} 秒</p>}<p>{r.note}</p></section>)}
  </>
}

export default function Learning({api,data}){
  const [scope,setScope]=useState('repository'),[tab,setTab]=useState(0),[result,setResult]=useState(null);
  const [topic,setTopic]=useState(''),[text,setText]=useState(''),[method,setMethod]=useState(''),[holdout,setHoldout]=useState(false);
  const [busy,setBusy]=useState(false),[error,setError]=useState(''),[notice,setNotice]=useState('');
  const serial=useRef(0);
  const scopes=[...new Set(['repository',...data.documents.filter(d=>d.status==='current').map(d=>d.scope||'repository')])];
  const latest=data.runs.filter(r=>r.kind==='explore'&&(r.scope||'repository')===scope).at(-1);
  const schedule=data.schedules.find(s=>s.id==='explore');
  async function refresh(){
    const req=++serial.current;
    try{const value=await api('/learning?scope='+encodeURIComponent(scope));if(req===serial.current)setResult(value)}
    catch(e){if(req===serial.current)setError(e.message)}
  }
  useEffect(()=>{refresh();return()=>{serial.current++}},[scope,latest?.id,latest?.status,data.feedback.length,data.server_time?.slice(0,16)]);
  async function send(path,fields,message){
    setBusy(true);setError('');setNotice('');
    try{await api(path==='/tasks'?path:'/learning'+path,{scope,...fields});await refresh();setNotice(message);return true}
    catch(e){setError(e.message);return false}finally{setBusy(false)}
  }
  const change=(id,action)=>send('/methods/'+id,{action,expected:result.versions[0]?.id||'original'},'策略状态已更新');
  const version=id=>id==='original'?'原始方法':result.methods.find(m=>m.id===id)?.hypothesis||id;
  const select=(m)=>{setMethod(m);setHoldout(!!m);setTopic('');setTab(1);setNotice('')};
  const calls=data.usage.find(u=>u.id===result?.day)?.calls||0;
  return <div className="learn">
    <div className="page-head"><div><div className="eyebrow">RESEARCH NOTEBOOK</div><h1>持续学习</h1><p>比较同一个问题的两种写法，积累你真正喜欢的研究方法。</p></div>
      <select aria-label="学习范围" disabled={busy} value={scope} onChange={e=>{setScope(e.target.value);setResult(null);select('');setText('');setTab(0);setError('')}}>{scopes.map(s=><option key={s} value={s}>{s==='repository'?'全项目':s}</option>)}</select>
    </div>
    {error&&<p className="alert" role="alert">{error}</p>}
    {notice&&<p className="note wide" role="status">{notice}</p>}
    {result&&<>
      <section className="learn-today">
        <div><div className="eyebrow">今日学习报告 · {result.day}</div><h2>{result.pending.length?result.pending.length+' 组对照等你选择':'没有待选对照'}</h2>
        <p>今日新增 {result.today.observations} 条观察 · {result.today.methods} 个假设 · {result.today.pairs} 组对照 · {result.today.votes} 次有效提交</p>
        <p>现行方法 · {result.selected?.approach||'原始研究方法'}</p></div>
        <div><b>模型额度 {calls} / {data.settings[0].daily_calls}</b><p>下次全项目探索<br/>{data.settings[0].paused?'已暂停':schedule?.enabled?date(schedule.next_due):'已停用'}</p><a href="#scheduler">调整计划与预算 ↗</a></div>
      </section>
      <div className="learn-nav">{tabs.map((t,i)=><button key={t} aria-pressed={tab===i} onClick={()=>{setTab(i);setError('');setNotice('')}}>{t}{i===0?' · '+result.pending.length:''}</button>)}</div>
      {tab===0&&<>
        {result.pending.map(p=><Pair pair={p} send={send} busy={busy} key={p.id}/>)}
        {!result.pending.length&&<section className="panel learn-empty"><h2>从一个你想研究的问题开始</h2><p>你可以只写「这个角度太熟悉了」，不必先定义好作品的标准。</p><button className="primary" onClick={()=>select('')}>开始探索</button></section>}
      </>}
      {tab===1&&<>
        <section className="panel"><h2>研究问题</h2><p className="muted">利用本地知识库探索。每组最多使用 1 次共享模型额度。不会自动联网查证或发布作品。</p>
        <textarea rows={3} maxLength={2000} placeholder="例如，怎样让没有背景知识的观众也愿意点开一期考古研究？" value={topic} onChange={e=>setTopic(e.target.value)}/>
        <label>尝试的方法<select value={method} onChange={e=>{setMethod(e.target.value);setHoldout(false)}}><option value="">自动探索或复测</option>{result.methods.filter(m=>!m.retired).map(m=><option key={m.id} value={m.id}>{m.hypothesis}</option>)}</select></label>
        {method&&<label><input type="checkbox" checked={holdout} onChange={e=>setHoldout(e.target.checked)}/> 用新题验证，隔离先前反馈与选择，不改变两种方法</label>}
        <button className="primary" disabled={busy||!topic.trim()||data.settings[0].paused||calls>=data.settings[0].daily_calls} onClick={()=>send('/tasks',{prompt:topic,method,holdout,kind:'explore',key:crypto.randomUUID()},'已进入任务队列，完成后可在匿名对照查看')}>生成匿名对照</button>
        <h3>只记下想法</h3><textarea rows={2} value={text} maxLength={4000} placeholder="这次研究哪里吸引你，或者为什么没有打动你？" onChange={e=>setText(e.target.value)}/>
        <button disabled={busy||!topic.trim()||!text.trim()} onClick={async()=>{if(await send('/observations',{topic,text},'观察已保存，后续同范围探索会读取'))setText('')}}>保存观察，不调用模型</button>
        </section>
        <section className="panel"><h2>观察记录 · {result.observations.length}</h2>{result.observations.map(o=><details key={o.id}><summary>{o.goal}</summary><p>{o.text}</p><small>{date(o.created)} · {o.source}</small></details>)}</section>
      </>}
      {tab===2&&<>
        <section className="panel"><h2>研究方法</h2><p className="muted">同一方法至少在两个不同题目获选，其中一次为指定新题验证，且无反证，才可由你采纳。重复题不增加题目数。选择只反映偏好，不能证明整体质量提升。</p>
        {!result.methods.length&&<p className="learn-empty">完成盲选后揭示假设与验证记录。</p>}
        {result.methods.map(m=><div className="learn-method" key={m.id}><span className="badge current">{states[m.state]}</span><h3>{m.hypothesis}</h3><p>{m.approach}</p><p className="muted">对照 · {m.baseline}</p><p>可能失效的情况 · {m.counterexample}</p><small>{m.id} · {m.wins} 次获选 · {m.topics} 个不同题目 · 新题获选 {m.holdout_win?'有':'无'} · {m.contrary.length} 条反证</small><div className="actions">
          {!m.retired&&<button disabled={busy} onClick={()=>select(m.id)}>用新题复测</button>}
          {m.eligible&&m.control===result.active&&<button className="primary" disabled={busy} onClick={()=>change(m.id,'adopt')}>采纳到本范围</button>}
          {!m.retired&&<button disabled={busy} onClick={()=>change(m.id,'retire')}>退役</button>}
        </div></div>)}</section>
        <section className="panel"><h2>版本记录</h2>{result.active!=='original'&&<button disabled={busy} onClick={()=>change('original','restore')}>恢复原始方法</button>}
        {result.versions.map(v=><div className="learn-method" key={v.id}><p>{date(v.created)} · {v.reason}</p><b>{version(v.method)}</b>{v.method!==result.active&&result.methods.some(m=>m.id===v.method&&m.eligible)&&<button disabled={busy} onClick={()=>change(v.method,'restore')}>恢复此版本</button>}</div>)}</section>
      </>}
      {tab===3&&<section className="panel"><h2>已选对照 · {result.closed.length}</h2><p className="muted">撤回后本组不再计入支持或反证，也不会重新作为盲选出现。</p>
      {result.trend.length>0&&<div className="table-scroll"><table><thead><tr>{['提交日期','候选获选','对照获选','都喜欢','都不喜欢','无法判断'].map(h=><th key={h}>{h}</th>)}</tr></thead><tbody>{result.trend.map(r=><tr key={r.day}><td>{r.day}</td>{['candidate','control','both','neither','unsure'].map(k=><td key={k}>{r[k]}</td>)}</tr>)}</tbody></table><p className="muted">每天的问题和方法可能不同，选择次数不能直接当作质量提升。</p></div>}
      {result.closed.map(p=><details key={p.id}><summary>{votes[p.vote.choice]} · {p.goal}</summary><small>{date(p.vote.created)} · {p.id}</small><p>候选为 {p.candidate_side.toUpperCase()} · {version(p.method)}</p><div className="learn-grid"><p>A · {p.a}</p><p>B · {p.b}</p></div><p>你的理由 · {p.vote.note||'未填写'}</p><details><summary>来源、输入与版本</summary><pre className="code">{JSON.stringify(p.provenance,null,2)}</pre></details><button disabled={busy} onClick={()=>send('/pairs/'+p.id+'/withdraw',{},'已撤回选择')}>撤回选择</button></details>)}</section>}
      {tab===4&&<Audience result={result} send={send} busy={busy}/>}
      {latest&&<p className="muted">最近探索 · {date(latest.created)} · {latest.error||latest.result?.message||latest.status}　<a href="#tasks">查看任务</a></p>}
    </>}
  </div>
}
