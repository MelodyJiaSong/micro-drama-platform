import { useEffect, useState } from 'react';
import './PublisherPage.css';

type Task = {
  id: string; platform: string; action: string; state: string; created_at: string;
  payload: { source_id?: string; metadata?: { title?: string; description?: string; caption?: string; tags?: string[] } };
  result: { url?: string; report?: string; state?: string; thumbnail_error?: string };
  error?: string;
};
type Asset = { asset_id: string; sha256: string };

async function api<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch('/api/publisher/' + path, init);
  const data = await response.json();
  if (!response.ok) throw new Error(typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail));
  return data as T;
}
const post = <T,>(path: string, body?: unknown) => api<T>(path, {
  method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body),
});
const labels: Record<string, string> = { prepared: '待执行', running: '执行中', completed: '已完成', unknown: '结果待核实', failed: '失败' };

export function PublisherPage(): JSX.Element {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const [platform, setPlatform] = useState('youtube');
  const [source, setSource] = useState('');
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [tags, setTags] = useState('');
  const [synthetic, setSynthetic] = useState(false);
  const [evidence, setEvidence] = useState('');
  const [approved, setApproved] = useState(false);
  const [video, setVideo] = useState<File>();
  const [cover, setCover] = useState<File>();
  const [prepared, setPrepared] = useState<Task>();
  const refresh = async () => setTasks(await api<Task[]>('tasks'));
  useEffect(() => {
    let active = true;
    const update = () => api<Task[]>('tasks').then(v => { if (active) { setTasks(v); setError(''); } })
      .catch(e => { if (active) setError(String(e.message)); });
    void update();
    const timer = window.setInterval(() => { void update(); }, 5000);
    return () => { active = false; window.clearInterval(timer); };
  }, []);

  async function asset(file: File): Promise<Asset> {
    const form = new FormData(); form.append('file', file);
    return api<Asset>('assets', { method: 'POST', body: form });
  }
  async function prepare(event: React.FormEvent) {
    event.preventDefault();
    if (!video || !approved) return;
    setBusy(true); setError('');
    try {
      const v = await asset(video);
      const assets: Record<string, string> = { video: v.asset_id };
      if (cover) assets[platform === 'youtube' ? 'thumbnail' : platform === 'douyin' ? 'cover_vertical' : 'cover'] = (await asset(cover)).asset_id;
      const terms = tags.split(/[,，\s]+/).filter(Boolean).map(t => t.replace(/^#/, ''));
      const task = await post<Task>('releases', {
        schema_version: 1, source_id: source, platform, assets,
        metadata: { title, description, tags: terms, caption: description, hashtags: terms, topics: terms, synthetic },
        quality: { approved: true, evidence, video_sha256: v.sha256 },
      });
      setPrepared(task); await refresh();
    } catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setBusy(false); }
  }
  async function execute(task: Task) {
    setBusy(true); setError('');
    try { await post('tasks/' + task.id + '/execute'); setPrepared(undefined); await refresh(); }
    catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setBusy(false); }
  }
  async function analytics() {
    setBusy(true); setError('');
    try { setPrepared(await post<Task>('actions', { action: 'analytics', days: 28 })); await refresh(); }
    catch (e) { setError(e instanceof Error ? e.message : String(e)); }
    finally { setBusy(false); }
  }
  return <main className="publisher-page">
    <h1>发布中心</h1>
    <p>YouTube 上传为私享；抖音和 TikTok 在发布服务所在电脑打开浏览器，核对后由你点击发布。</p>
    {error && <p role="alert">{error}</p>}
    <form onSubmit={e => void prepare(e)}>
      <label>平台 <select value={platform} onChange={e => setPlatform(e.target.value)}><option value="youtube">YouTube</option><option value="douyin">抖音</option><option value="tiktok">TikTok</option></select></label>
      <label>作品标识 <input required value={source} placeholder="系列 / 集数 / 版本" onChange={e => setSource(e.target.value)} /></label>
      <label>标题 <input required value={title} onChange={e => setTitle(e.target.value)} /></label>
      <label>描述 <textarea required rows={4} value={description} onChange={e => setDescription(e.target.value)} /></label>
      <label>标签 <input value={tags} onChange={e => setTags(e.target.value)} placeholder="逗号分隔" /></label>
      <label>成片 <input required type="file" accept="video/mp4,video/quicktime,video/webm" onChange={e => { setVideo(e.target.files?.[0]); setApproved(false); }} /></label>
      <label>封面（可选） <input type="file" accept="image/png,image/jpeg" onChange={e => setCover(e.target.files?.[0])} /></label>
      <label><input type="checkbox" checked={synthetic} onChange={e => setSynthetic(e.target.checked)} />包含 AI 生成内容</label>
      <label>质检依据 <input required value={evidence} onChange={e => setEvidence(e.target.value)} placeholder="审查记录或人工验收说明" /></label>
      <label><input required type="checkbox" checked={approved} onChange={e => setApproved(e.target.checked)} />我已核对本次成片与质检依据，确认可以交付</label>
      <button disabled={busy} type="submit">{busy ? '处理中…' : '准备发布任务'}</button>
    </form>
    {prepared && <section aria-label="待执行任务"><h2>任务已准备</h2><p>{prepared.platform} · {prepared.payload.metadata?.title || prepared.action} · {labels[prepared.state]}</p>
      {prepared.payload.metadata && <div><p style={{ whiteSpace: 'pre-wrap' }}>{prepared.payload.metadata.description || prepared.payload.metadata.caption}</p><p>{prepared.payload.metadata.tags?.join(' · ')}</p><p>作品：{prepared.payload.source_id}</p></div>}
      <p>任务 ID：{prepared.id}</p>{prepared.state === 'prepared' && <button disabled={busy} onClick={() => void execute(prepared)}>{prepared.action === 'analytics' ? '读取频道数据' : prepared.platform === 'youtube' ? '确认上传为私享' : '打开浏览器填表'}</button>}</section>}
    <h2>发布记录</h2>
    <button disabled={busy} onClick={() => void analytics()}>准备近 28 天频道报告</button>
    <div className="publisher-records"><table><thead><tr><th>作品</th><th>平台</th><th>操作</th><th>状态</th><th>结果</th></tr></thead><tbody>
      {tasks.map(task => <tr key={task.id}><td>{task.payload.metadata?.title || task.payload.source_id || task.id.slice(0, 8)}</td><td>{task.platform}</td><td>{task.action}</td><td>{labels[task.state] || task.state}{task.result.state && ' · ' + task.result.state}</td>
        <td>{task.result.url && <a href={task.result.url} target="_blank" rel="noreferrer">查看视频</a>}{task.error && <span>{task.error}</span>}{task.state === 'prepared' && <button onClick={() => setPrepared(task)}>查看待执行任务</button>}
        {task.result.report && <details><summary>频道报告</summary><pre style={{ whiteSpace: 'pre-wrap' }}>{task.result.report}</pre></details>}</td></tr>)}
    </tbody></table></div>
    {!tasks.length && <p>暂无发布记录。</p>}
  </main>;
}
