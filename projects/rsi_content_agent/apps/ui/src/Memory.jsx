import React, {useEffect, useState, useRef} from 'react';

const names = {sessions:'会话',memories:'候选与经验',context_receipts:'读回记录',conversation_sources:'接入来源',messages:'可见对话',candidate:'待验证',accepted:'已确认',rejected:'已撤回',correction:'纠正',preference:'偏好',acceptance:'局部认可',caught_up:'已追平',backfilling:'回填中',excluded:'范围外 · 未采集',unsupported:'格式未识别',error:'读取失败'};
const date = x => x ? new Date(x).toLocaleString('zh-CN') : '—';
names.context='语义发现';

export default function Memory({api, enqueue}) {
 const requestSequence=useRef(0);
 const [summary,setSummary]=useState(null),[kind,setKind]=useState('memories'),[rows,setRows]=useState([]),[query,setQuery]=useState(''),[filter,setFilter]=useState(''),[session,setSession]=useState(''),[error,setError]=useState(''),[detail,setDetail]=useState(null),[scope,setScope]=useState('repository'),[draft,setDraft]=useState(''),[recall,setRecall]=useState(null),[busy,setBusy]=useState(false),[sources,setSources]=useState(false),[more,setMore]=useState(false);
 async function load(reset=true){
   const ticket=++requestSequence.current;
   try{const cursor=!reset&&rows.length?'&before='+rows.at(-1)._cursor:'';
     const result=await api('/memory/page/'+kind+'?session='+encodeURIComponent(session)+'&q='+encodeURIComponent(filter)+cursor);
     if(ticket!==requestSequence.current)return;
     setRows(previous=>reset?result.items:[...previous,...result.items]);setMore(result.items.length===80);setError('');
   }catch(e){if(ticket===requestSequence.current)setError(e.message)}
 }
 useEffect(()=>{let active=true;const update=()=>api('/memory').then(r=>active&&setSummary(r)).catch(e=>active&&setError(e.message));update();const id=setInterval(update,5000);return()=>{active=false;clearInterval(id)}},[]);
 useEffect(()=>{load()},[kind,session,filter]);
 async function open(row){try{const d=await api('/memory/items/'+row.id);setDetail(d);setScope(d.scope);setDraft(d.text)}catch(e){setError(e.message)}}
 async function review(action){setBusy(true);try{const r=await api('/memory/items/'+detail.id,{action,scope,text:draft});setDetail({...detail,...r});await load()}catch(e){setError(e.message)}finally{setBusy(false)}}
 async function retrieve(){setBusy(true);try{setRecall(await api('/memory/recall',{scope,query,session,consumer:'ui'}));setError('')}catch(e){setError(e.message)}finally{setBusy(false)}}
 const counts=summary?.counts||{},allSources=summary?.sources||[],sourceCounts=summary?.source_counts||{};
 return <>
  <div className="page-head"><div><div className="eyebrow">CONVERSATIONS → EXPERIENCE → CONTEXT</div><h1>会话与经验</h1><p>查看原话、核对经验，并追踪后续任务实际读回了哪些材料。</p></div><div className="actions"><button onClick={()=>enqueue('collect')}>立即收集</button><button onClick={()=>enqueue('learn')}>分析候选</button><button onClick={()=>load()}>刷新列表</button></div></div>
  {error&&<div role="alert" className="error">{error}</div>}
  <div className="memory-stats">{[['已保存会话',counts.sessions||0],['已保存可见消息',counts.messages||0],['经验候选及已确认',counts.memories_active??counts.memories??0],['读回回执',counts.context_receipts||0]].map(([label,n])=><section className="panel" key={label}><small>{label}</small><h2>{n.toLocaleString()}</h2></section>)}</div>
  <section className="panel"><div className="panel-head"><div><h2>采集状态</h2><p>{summary?.collector?.coverage||'等待首次采集'}。不读取隐藏推理，也不把工具通知当用户反馈。</p></div><button onClick={()=>setSources(!sources)}>{sources?'收起':'查看'}接入明细</button></div>
   <p>最近扫描：{date(summary?.collector?.updated)} · 待回填文件：{summary?.collector?.pending_files??'—'} · 已追平：{sourceCounts.caught_up||0} · 排除：{sourceCounts.excluded||0} · 未识别或失败：{(sourceCounts.unsupported||0)+(sourceCounts.error||0)}</p>
   <p className="muted">收集计划：{summary?.schedules?.find(s=>s.id==='collect')?.enabled?'已启用':'已停用'}，每 {(summary?.schedules?.find(s=>s.id==='collect')?.interval||43200)/3600} 小时；语义分析计划：{summary?.schedules?.find(s=>s.id==='learn')?.enabled?'已启用':'已停用'}，每 {(summary?.schedules?.find(s=>s.id==='learn')?.interval||43200)/3600} 小时。历史余量等待下个周期，不会自动加速。仅接入本机已落盘且属于本仓库的主会话；候选不等于正确经验。</p>
   <p>待语义分析：{counts.semantic_pending??'—'} · 已分析：{counts.semantic_analyzed??'—'} · 今日模型调用：{summary?.budget?.used??'—'} / {summary?.budget?.limit??'—'}。{summary?.budget&&summary.budget.used>=summary.budget.limit?'今日预算已用完；本地收集与检索继续，语义分析等待预算恢复。':'每批分析至多 32 条用户发言，包含短评和历史回填。'}</p>
   <p className="muted">消息角色来自日志，不是人工身份验证。已过滤可识别的自动审稿派单；无法识别的自动消息仍可能混入候选，可在证据面板撤回。</p>
   {!!sourceCounts.error&&<button onClick={()=>api('/memory/retry',{}).catch(e=>setError(e.message))}>重试失败来源</button>}
   {sources&&<div className="memory-source-list"><p>显示最多 80 条待处理或异常来源；完整列表见下方「接入来源」。</p>{allSources.map(s=><details key={s.id}><summary>{s.provider} · {names[s.status]||s.status} · {s.session_id||s.id}</summary><pre className="code">{JSON.stringify(s,null,2)}</pre></details>)}</div>}
  </section>
  <section className="panel"><div className="panel-head"><div><h2>检索与读回</h2><p>返回与当前目标相关的历史证据。跨会话只提示多次出现的创作假设。原话沿用原范围，全项目经验需你明确确认。回执证明材料已返回，不证明已采纳。</p></div></div>
   <div className="memory-controls"><input aria-label="经验检索目标" placeholder="当前任务或要避免的问题" value={query} onChange={e=>setQuery(e.target.value)}/><input aria-label="检索适用范围" value={scope} onChange={e=>setScope(e.target.value)} placeholder="drama:剧目录 或 repository"/><button disabled={busy||!query.trim()} onClick={retrieve}>检索并记录读回</button></div>
   {recall&&<div><p>回执 {recall.receipt_id} · {recall.matches.length} 条 · {recall.instruction}</p>{recall.craft_hypotheses?.map(h=><p key={h.hypothesis}>待验证 · {h.sessions} 个会话 · {h.hypothesis}</p>)}{recall.matches.map(m=><button className="memory-hit" key={m.id} onClick={()=>open(m)}>{names[m.status]} · {m.text.slice(0,180)}</button>)}</div>}
  </section>
  <section className="panel"><div className="memory-controls">{['memories','sessions','context_receipts','conversation_sources'].map(k=><button className={kind===k?'primary':''} key={k} onClick={()=>{setKind(k);setSession('')}}>{names[k]}</button>)}<input aria-label="搜索会话记录" placeholder="搜索原话、剧名或 ID" value={filter} onChange={e=>setFilter(e.target.value)}/></div>
   {session&&<p>正在查看 {session} <button onClick={()=>{setSession('');setKind('sessions')}}>返回会话</button></p>}
   <p className="muted">{kind==='memories'?'自动筛选保留纠正、偏好与局部认可。未提取的普通对话仍可在会话中搜索；长消息有截断标记。':kind==='messages'?'按入库顺序倒序展示；来源时间、偏移和哈希可展开核对。':'所有记录均来自本机真实数据。'}</p>
   {!rows.length&&<p className="empty">暂无匹配记录</p>}
   <div className="memory-list">{rows.map(row=><article key={row.id} className="memory-row">
     {kind==='memories'?<><div><span className={'badge '+row.status}>{names[row.status]}</span> <span>{names[row.kind]} · {row.provider} · {row.scope}</span></div><p className="memory-text">{row.text.slice(0,500)}{row.text.length>500?'…':''}</p><small>{date(row.created)} · {row.semantic_status==='analyzed'?'已有模型分析（仍需验证）':'原话信号筛选 · 待语义分析'}</small><button onClick={()=>open(row)}>证据与修订</button></>
     :kind==='sessions'?<><h3>{row.title||row.id}</h3><p>{row.provider} · {row.messages} 条 · {row.scope} {row.status==='excluded'?'· 已排除出经验检索（保留历史核对）':''}</p><small>{date(row.last_time)}</small><button onClick={()=>{setSession(row.id);setKind('messages');setFilter('')}}>阅读会话</button></>
     :kind==='messages'?<><strong>{row.role==='user'?'用户':'助手'} · {date(row.time)}</strong><p className="memory-text">{row.text}</p>{row.truncated&&<span className="badge">显示内容已截断，原始日志仍保留</span>}{row.redacted&&<span className="badge">包含已脱敏字段</span>}<details><summary>来源与指纹</summary><pre className="code">{JSON.stringify({...row,text:undefined},null,2)}</pre></details></>
     :kind==='conversation_sources'?<><strong>{row.provider} · {names[row.status]||row.status}</strong><p>{row.session_id||row.id}</p><details><summary>读取位置与状态</summary><pre className="code">{JSON.stringify(row,null,2)}</pre></details></>
     :<><strong>{date(row.created)} · {row.consumer}</strong><p>{row.query}</p><p>{row.scope} · {row.memory_ids.length} 条经验</p><details><summary>当次返回的证据快照</summary><pre className="code">{JSON.stringify(row,null,2)}</pre></details></>}
   </article>)}</div>{more&&<button onClick={()=>load(false)}>加载更早记录</button>}
  </section>
  {detail&&<div className="memory-overlay" role="dialog" aria-modal="true" aria-label="经验证据与修订"><div className="memory-dialog"><button className="memory-close" onClick={()=>setDetail(null)}>关闭</button><h2>经验证据与修订</h2><p>{detail.provider} · {names[detail.status]} · {detail.id}</p><p>{detail.reason}</p><p className="muted">{detail.scope_reason}。{detail.acceptance_boundary}。</p>
   {error&&<p role="alert" className="error">{error}</p>}
   {detail.analysis&&<section className="panel"><h3>模型分析 · 候选结论</h3><p>{detail.analysis.lesson}</p>{detail.analysis.craft&&<p>创作假设 · {detail.analysis.craft}<br/>{detail.analysis.stance==='support'?'支持':'反例'} · {detail.analysis.quote}</p>}<p>理由：{detail.analysis.reason}</p><p>不确定性：{detail.analysis.uncertainty}</p><p>判断有用：{detail.analysis.useful?'是':'否'} · 运行 {detail.analysis_run}</p></section>}
   <label>适用范围<input value={scope} onChange={e=>setScope(e.target.value)}/></label><p className="muted">repository 表示经你确认适用于整个项目；drama:目录名 表示仅该剧；session:会话 ID 表示仅原会话。</p><label>经验正文<textarea rows={8} value={draft} onChange={e=>setDraft(e.target.value)}/></label><div className="actions"><button disabled={busy} onClick={()=>review('accept')}>确认内容与范围</button><button disabled={busy} onClick={()=>review('reject')}>撤回，不再读回</button><button disabled={busy} onClick={()=>review('restore')}>恢复为候选</button></div><h3>原始对话证据</h3>{detail.source_messages.filter(Boolean).map(m=><article className="memory-row" key={m.id}><strong>{m.role==='user'?'用户原话':'之前的助手回复'} · {date(m.time)}</strong><p className="memory-text">{m.text}</p><small>来源 {m.source_id} · 偏移 {m.offset} · SHA256 {m.original_sha256}</small></article>)}
  </div></div>}
 </>;
}
