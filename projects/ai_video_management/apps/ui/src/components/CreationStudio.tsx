import { useEffect, useRef, useState } from "react";
import { checkJimengSession, fetchVoiceModels, generateMedia, prepareJimeng, queryJimeng, submitJimeng, type VoiceModel } from "../api";
import { ApiError } from "../types";
import {
  initialOptions, MODE_COSTS, MODE_FIELDS, MODE_LABELS, normalizeOptions, toolArtifactUrl,
  type CreationMode, type CreationTaskResult, type ToolCatalog,
} from "../lib/toolWorkbench";



function message(error: unknown): string {
  if (error instanceof ApiError && typeof error.detail?.message === "string") return error.detail.message;
  return error instanceof Error ? error.message : String(error);
}

export function CreationStudio({ catalog, initialMode, onModelChange }: { catalog: ToolCatalog; initialMode: CreationMode; onModelChange?: (model: string) => void }): JSX.Element {
  const activeKey = `creation.active.${initialMode}`;
  const savedRequest = useRef<{ id: string; kind: string; prompt: string; options: Record<string, unknown> } | null>(null);
  const [voices, setVoices] = useState<{ id: string; name: string }[]>([]);
  const [voiceModels, setVoiceModels] = useState<VoiceModel[]>([]);
  const [model, setModel] = useState("");
  const [reviewRejected, setReviewRejected] = useState(false);
  useEffect(() => { onModelChange?.(model); }, [model, onModelChange]);
  useEffect(() => {
    if (initialMode !== "audio") return;
    let live = true;
    fetchVoiceModels().then(data => {
      if (!live) return;
      if (data.models) setVoiceModels(data.models);
      setModel(current => current || data.default_model || "");
    }).catch(() => {});
    return () => { live = false; };
  }, [initialMode]);
  const [mode, setMode] = useState<CreationMode>(initialMode);
  const [values, setValues] = useState<Record<string, string>>(() => initialOptions(initialMode));
  const [task, setTask] = useState<CreationTaskResult | null>(null);
  const [queryId, setQueryId] = useState("");
  const [waitS, setWaitS] = useState(0);
  const [download, setDownload] = useState(true);
  const [confirmed, setConfirmed] = useState(false);
  const [productionTarget, setProductionTarget] = useState("");
  const [busy, setBusy] = useState("");
  const [error, setError] = useState("");
  const [sessionState, setSessionState] = useState(catalog.session_state);
  const [sessionMessage, setSessionMessage] = useState("");
  const loginRequired = !["cached", "configured", "ready"].includes(sessionState);

  useEffect(() => {
    try {
      const raw = sessionStorage.getItem(activeKey);
      if (raw && initialMode === "audio") {
        const saved = JSON.parse(raw) as NonNullable<typeof savedRequest.current>;
        if (typeof saved.id === "string" && typeof saved.prompt === "string") {
          savedRequest.current = saved;
          setModel(typeof saved.options.model === "string" ? saved.options.model : "");
          setReviewRejected(saved.options.model === "eleven_v4");
          const nextMode = saved.kind === "voice_direction" ? "audio_omni" : "audio";
          setMode(nextMode);
          const settings = saved.options.voice_settings && typeof saved.options.voice_settings === "object" ? saved.options.voice_settings : {};
          setValues({ ...initialOptions(nextMode), ...Object.fromEntries(Object.entries({ ...saved.options, ...settings }).map(([k, v]) => [k, String(v)])), text: saved.prompt });
          setError("发现上次未完成的配音，点击生成将继续同一作品。");
        }
      }
    } catch { /* Invalid browser cache does not alter persisted server tasks. */ }
  }, [activeKey, initialMode]);
  const isVoice = mode === "audio" || mode === "audio_omni";
  const selectedModel = voiceModels.find(item => item.id === model);
  const isEleven = model === "eleven_v4";
  useEffect(() => {
    if (!selectedModel?.voices.length) return;
    setVoices(selectedModel.voices);
    setValues(current => selectedModel.voices.some(voice => voice.id === current.voice_id)
      ? current : { ...current, voice_id: selectedModel.voices[0].id });
  }, [selectedModel]);
  const pending = Boolean(task?.sent && !task.result.complete && task.result.status !== 30);
  const [submitUncertain, setSubmitUncertain] = useState(false);
  const [pollVersion, setPollVersion] = useState(0);
  useEffect(() => {
    if (!isVoice || !task?.sent || task.result.complete || task.result.status === 30 || submitUncertain) return;
    let stopped = false;
    let timer: ReturnType<typeof setTimeout>;
    let count = 0;
    const id = task.submit_id;
    const poll = async (): Promise<void> => {
      if (stopped) return;
      setBusy("query");
      try {
        const result = await queryJimeng(mode, id, 0, true);
        if (stopped) return;
        setTask(result);
        if (result.result.complete || result.result.status === 30) { savedRequest.current = null; sessionStorage.removeItem(activeKey); }
        if (result.result.status === 30) setError("配音生成失败，请查看任务详情。");
        else if (!result.result.complete && ++count < 60) timer = setTimeout(() => void poll(), 5000);
        else if (!result.result.complete) setError("自动等待已暂停，可查询原任务继续获取结果；请勿重复生成。");
      } catch (err) { if (!stopped) setError(message(err)); }
      finally { if (!stopped) setBusy(""); }
    };
    timer = setTimeout(() => void poll(), 1000);
    return () => { stopped = true; clearTimeout(timer); };
  }, [isVoice, mode, task?.submit_id, task?.sent, task?.result.complete, task?.result.status === 30, submitUncertain, pollVersion]);

  const generateVoice = async (): Promise<void> => {
    setBusy("submit"); setError("");
    if (!savedRequest.current) {
      const { text: _text, ...options } = normalizeOptions(mode, values);
      const modelOptions = isEleven ? { voice_id: values.voice_id, voice_settings: Object.fromEntries(
        (selectedModel?.parameters ?? []).filter(p => p.type === "number").map(p => [p.key, Number(values[p.key] ?? p.default)])
      ) } : options;
      savedRequest.current = { id: crypto.randomUUID(), kind: mode === "audio" ? "voice" : "voice_direction", prompt: values.text, options: { ...modelOptions, model } };
      sessionStorage.setItem(activeKey, JSON.stringify(savedRequest.current));
    }
    const request = savedRequest.current;
    try {
      const result = await generateMedia(request.id, request.kind, request.prompt, request.options, catalog.authorization_phrase);
      setTask(result); setQueryId(result.submit_id); setSubmitUncertain(false); setSessionState("ready");
      setPollVersion(version => version + 1);
      if (result.result.complete || result.result.status === 30) { savedRequest.current = null; sessionStorage.removeItem(activeKey); }
    } catch (err) { setError(message(err)); setSubmitUncertain(true); }
    finally { setBusy(""); }
  };

  const changeMode = (next: CreationMode): void => {
    if (pending || submitUncertain || busy || savedRequest.current) return;
    setMode(next); setValues(initialOptions(next)); setTask(null); setQueryId(""); setConfirmed(false); setError("");
  };

  const prepare = async (): Promise<void> => {
    setBusy("prepare"); setError("");
    try {
      const result = await prepareJimeng(mode, normalizeOptions(mode, values));
      setTask(result); setQueryId(result.submit_id); setConfirmed(false);
    } catch (err) { setError(message(err)); setTask(null); }
    finally { setBusy(""); }
  };

  const submit = async (): Promise<void> => {
    if (!task) return;
    setBusy("submit"); setError("");
    try { setTask(await submitJimeng(task.submit_id, catalog.authorization_phrase, productionTarget)); }
    catch (err) { setError(message(err)); }
    finally { setBusy(""); }
  };

  const query = async (): Promise<void> => {
    setBusy("query"); setError("");
    try { const result = await queryJimeng(mode, queryId, waitS, download); setTask(result); if (result.result.complete || result.result.status === 30) setSubmitUncertain(false); }
    catch (err) { setError(message(err)); }
    finally { setBusy(""); }
  };

  const checkSession = async (): Promise<void> => {
    setBusy("session"); setError(""); setSessionMessage("");
    try {
      const result = await checkJimengSession();
      setSessionState(result.state); setSessionMessage(result.message);
    } catch (err) { setError(message(err)); setSessionState("needs_login"); }
    finally { setBusy(""); }
  };

  return <section className="jimeng-studio studio-layout"><div className="studio-composer">
    {["video", "avatar", "action"].includes(mode) && <label>所属作品目录
      <input value={productionTarget} onChange={event => setProductionTarget(event.target.value)} placeholder="例如 ai_videos/剧名 或 edu_videos/tansuo/t01_inside_a_chip" />
      <small>该作品的出片检查清单全部完成后才能生成。</small>
    </label>}
    <div className="tool-section-heading"><div><h2>{isEleven ? selectedModel?.name : MODE_LABELS[mode]}</h2><p>{mode === "video" ? "Seedance 2.5 · 480P · 文字生成视频" : mode === "music" ? "SeedMusic 1.0 · 文字生成音乐" : `${selectedModel?.name ?? "服务当前配音模型"} · 让文字拥有声音`}</p></div></div>
    {isVoice && <label className="voice-model-picker">配音模型<select value={model} disabled={Boolean(savedRequest.current) || Boolean(busy)} onChange={event => {
      const next = voiceModels.find(item => item.id === event.target.value);
      if (!next?.available) return;
      setModel(next.id); setMode("audio"); setTask(null); setVoices(next.voices); setValues(prev => ({ text: prev.text, voice_id: next.voices[0]?.id ?? "" }));
    }}>{voiceModels.length ? voiceModels.map(item => <option key={item.id} value={item.id} disabled={!item.available || (item.provider === "elevenlabs" && !reviewRejected)}>{item.name}{item.available ? "" : "（当前不可用）"}</option>) : <option value="">正在读取服务配音目录…</option>}</select></label>}
    {isVoice && <label className="inline-check"><input type="checkbox" checked={reviewRejected} disabled={Boolean(savedRequest.current) || Boolean(busy)} onChange={event => {
      const rejected = event.target.checked;
      setReviewRejected(rejected);
      const fallback = voiceModels.find(item => item.provider === "elevenlabs" && item.available);
      const jimeng = voiceModels.find(item => item.provider === "jimeng" && item.available);
      const next = rejected ? fallback : selectedModel?.provider === "elevenlabs" ? jimeng : undefined;
      if (next) { setModel(next.id); setMode("audio"); setTask(null); setValues(current => ({ ...current, voice_id: next.voices[0]?.id ?? "" })); }
    }} />本条审查未通过，改用 ElevenLabs</label>}
    {isVoice && voiceModels.filter(item => !item.available).map(item => <p key={item.id} className="history-empty">{item.reason}</p>)}
    {isEleven ? <p className="jimeng-mode-note">{selectedModel?.description}</p> : <div className="jimeng-mode-note" role="status"><strong>{sessionState === "ready" ? "即梦已连接" : "生成时自动连接即梦"}</strong><p>{sessionMessage || "自动复用你的登录。仅在登录过期或浏览器要求授权时提示处理。"}</p><button disabled={Boolean(busy)} onClick={() => void checkSession()}>{busy === "session" ? "正在连接…" : "检查连接"}</button></div>}
    {initialMode === "audio" && !isEleven && <div className="jimeng-mode-tabs" role="tablist" aria-label="配音方式">{(["audio", "audio_omni"] as CreationMode[]).map(item => <button key={item} role="tab" disabled={pending || submitUncertain || Boolean(busy) || Boolean(savedRequest.current)} aria-selected={mode === item} onClick={() => changeMode(item)}>{item === "audio" ? "文本朗读" : "全能配音"}</button>)}</div>}
    <p className="studio-cost">{isEleven ? "使用 ElevenLabs 账户额度，实际费用以账户账单为准。" : MODE_COSTS[mode]}</p>
    <div className="jimeng-form">
      {MODE_FIELDS[mode].filter(field => field.kind !== "json").map(field => <label key={field.key} className={field.kind === "textarea" || field.kind === "json" ? "jimeng-field-wide" : ""}>
        <span>{field.key === "voice_id" ? "音色" : field.label}</span>
        {field.key === "voice_id" ? <select disabled={Boolean(savedRequest.current) || Boolean(busy)} value={values.voice_id} onChange={event => { setValues(prev => ({ ...prev, voice_id: event.target.value })); if (task?.operation === "prepare") { setTask(null); setConfirmed(false); } }}>
          {voices.map(voice => <option key={voice.id} value={voice.id}>{voice.name}</option>)}
        </select> : field.kind === "textarea" || field.kind === "json" ? <textarea
          disabled={isVoice && (Boolean(savedRequest.current) || Boolean(busy))} className={field.kind === "json" ? "json-input" : ""} rows={field.kind === "json" ? 5 : 3}
          value={values[field.key] ?? ""} placeholder={field.placeholder}
          onChange={event => { setValues(prev => ({ ...prev, [field.key]: event.target.value })); if (task?.operation === "prepare") { setTask(null); setConfirmed(false); } }}
        /> : field.kind === "select" ? <select disabled={isVoice && (Boolean(savedRequest.current) || Boolean(busy))} value={values[field.key]} onChange={event => { setValues(prev => ({ ...prev, [field.key]: event.target.value })); if (task?.operation === "prepare") { setTask(null); setConfirmed(false); } }}>
          {field.choices?.map(choice => <option key={choice}>{choice}</option>)}
        </select> : <input
          type={field.kind === "number" ? "number" : "text"} value={values[field.key] ?? ""} placeholder={field.placeholder}
          onChange={event => { setValues(prev => ({ ...prev, [field.key]: event.target.value })); if (task?.operation === "prepare") { setTask(null); setConfirmed(false); } }}
        />}
        {field.help && field.key !== "voice_id" && field.key !== "text" && <small>{field.help}</small>}
      </label>)}
      {isEleven && selectedModel?.parameters.filter(p => p.type === "number").map(p => <label key={p.key}>
        <span>{p.label}</span><input type="number" min={p.min} max={p.max} step={p.step} value={values[p.key] ?? p.default}
          disabled={Boolean(busy) || Boolean(savedRequest.current)} onChange={event => setValues(prev => ({ ...prev, [p.key]: event.target.value }))} />
      </label>)}
    </div>
    {isVoice ? <div className="jimeng-action-row"><button className="primary" disabled={Boolean(busy) || (pending && !error) || !values.text?.trim() || selectedModel?.available === false || (!selectedModel && !savedRequest.current)} onClick={() => void generateVoice()}>{error && savedRequest.current ? "继续此作品（不会重复提交）" : pending || busy ? "正在生成配音…" : "生成配音（可能扣积分）"}</button><span>点击即确认本次生成；完成后自动显示播放器。</span></div> : <div className="jimeng-action-row">
      <button className="primary" disabled={Boolean(busy)} onClick={() => void prepare()}>{busy === "prepare" ? "正在准备…" : "预览生成参数"}</button>
      <span>先预览参数，再确认生成</span>
    </div>}
    {!isVoice && task?.operation === "prepare" && <div className="jimeng-submit-box">
      <h3>确认生成</h3><p className="studio-prompt">{String(task.result && values.text || "")}</p>
      <p>请核对提示词、参数与积分说明。</p>
      <label className="jimeng-confirm"><input type="checkbox" checked={confirmed} onChange={event => setConfirmed(event.target.checked)} /><span>{catalog.authorization_phrase}</span></label>
      <button className="danger-action" disabled={!confirmed || Boolean(busy) || loginRequired || mode === "image"} onClick={() => void submit()}>{busy === "submit" ? "正在提交一次…" : "确认并提交一次（可能扣积分）"}</button>
      {mode === "image" && <p className="tool-warning">当前制作规则禁用即梦出图，因此只能离线构造。实际图片测试请打开左侧「Codex：文字生成图片」。</p>}
    </div>}
    </div><div className="studio-results"><header><h2>生成结果</h2><span>当前创作</span></header>
    {!task && <div className="studio-empty"><span aria-hidden="true">✧</span><h3>你的作品将在这里出现</h3><p>在左侧描述你的想法，完成参数预览后开始生成。</p></div>}
    {isVoice && pending && !error && <p role="status">正在等待配音结果，无需手动刷新。若查询出错，可在下方恢复原任务。</p>}
    {task && <div className="jimeng-task-card">
      <h3>{task.operation === "prepare" ? "已构造，尚未发送" : task.operation === "submit" ? "提交回执" : "原任务查询结果"}</h3>
      <details><summary>任务详情</summary><dl><div><dt>模式</dt><dd>{MODE_LABELS[task.mode]}</dd></div><div><dt>submit_id</dt><dd><code>{task.submit_id}</code></dd></div><div><dt>审计输出</dt><dd><code>{task.target}</code></dd></div></dl></details>
      {task.warnings.filter(Boolean).map(warning => <p className="tool-warning" key={warning}>{warning}</p>)}
      <p>{task.operation === "prepare" ? "参数已就绪，请在左侧确认生成。" : task.next_action}</p>
      {(task.artifacts ?? []).map(artifact => <div className="tool-artifact" key={artifact.name}>
        <strong>{artifact.kind === "audio" ? "生成的音频" : artifact.kind === "video" ? "生成的视频" : "生成的图片"}</strong>
        {artifact.kind === "audio" ? <audio controls preload="metadata" src={toolArtifactUrl(artifact)} /> :
          artifact.kind === "video" ? <video controls preload="metadata" src={toolArtifactUrl(artifact)} /> :
            <img src={toolArtifactUrl(artifact)} alt={`即梦任务 ${artifact.submit_id} 的生成结果`} />}
        <a href={toolArtifactUrl(artifact)} download={artifact.name}>下载 {artifact.name}</a>
      </div>)}
      <details><summary>查看完整请求 / 回执 JSON</summary><pre>{JSON.stringify(task.result, null, 2)}</pre></details>
    </div>}
    {!isVoice && <details className="jimeng-query-box" open={Boolean(task && task.operation !== "prepare")}> <summary>查询任务 / 恢复已有任务</summary>

      <p>可查询本页构造的 ID，也可粘贴以前已提交的 ID。此操作不会创建新任务。</p>
      <div className="jimeng-query-controls">
        <label>原 submit_id<input value={queryId} onChange={event => setQueryId(event.target.value)} placeholder="xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" /></label>
        <label>本次最长等待<select value={waitS} onChange={event => setWaitS(Number(event.target.value))}><option value={0}>不等待</option><option value={30}>30 秒</option><option value={60}>60 秒</option></select></label>
        <label className="inline-check"><input type="checkbox" checked={download} onChange={event => setDownload(event.target.checked)} />成功时下载媒体</label>
        <button disabled={!queryId.trim() || Boolean(busy) || loginRequired} onClick={() => void query()}>{busy === "query" ? "正在查询原 ID…" : "查询同一任务"}</button>
      </div>
    </details>}
    {error && <div role="alert" className="tool-error"><strong>操作未完成</strong><p>{error}</p><p>任务已保存，继续同一作品会恢复查询，不会重复提交。</p></div>}
    </div>
  </section>;
}
