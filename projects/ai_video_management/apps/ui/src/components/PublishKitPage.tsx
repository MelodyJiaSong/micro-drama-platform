import { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { fetchFile, mediaUrl } from '../api';
import './PublishKitPage.css';

type Cover = { label: string; ratio: string; width: number; height: number; path: string; filename: string };
type Platform = {
  id: string; name: string; cover_ratio: string; title: string; description: string; topics: string[];
  settings: { label: string; value: string }[]; steps: string[]; chapters?: string; tags?: string[]; comment?: string;
  playlist?: { title: string; description?: string };
};
export type PublishKit = {
  status_label?: string; video_label?: string;
  platforms?: Platform[]; preview_url?: string; cover_note?: string;
  attachments?: { label: string; path: string; filename: string; content?: string }[];
  schema_version: 1; name: string; version: string; account: string; title: string; description: string;
  topics: string[]; video: { path: string; filename: string; duration: string; resolution: string; size: string };
  covers: Cover[]; settings: { label: string; value: string }[]; steps: string[];
  sources: { title: string; url: string }[]; chapters: string; text_file: string;
};

function CopyField({ label, value, rows = 3 }: { label: string; value: string; rows?: number }): JSX.Element {
  const [message, setMessage] = useState('');
  const copy = async (): Promise<void> => {
    try { await navigator.clipboard.writeText(value); setMessage('已复制'); }
    catch { setMessage('请选中文本后按 Ctrl+C 复制'); }
  };
  return <section className="publish-kit-field">
    <div className="publish-kit-field-head"><label htmlFor={`kit-${label}`}>{label}</label>
      <button type="button" onClick={() => void copy()}>复制{label}</button></div>
    <textarea id={`kit-${label}`} readOnly rows={rows} value={value} onFocus={event => event.currentTarget.select()} />
    <span className="publish-kit-copy-status" role="status">{message}</span>
  </section>;
}

export function PublishKitPage(): JSX.Element {
  const [params] = useSearchParams();
  const path = (params.get('path') || '').replace(/\/+$/, '');
  const language = params.get('lang') === 'en' ? 'en' : 'zh';
  const requestedPlatform = params.get('platform') || '';
  const [kit, setKit] = useState<PublishKit>();
  const [platformId, setPlatformId] = useState('');
  const [error, setError] = useState('');
  useEffect(() => {
    let active = true; setKit(undefined); setError('');
    if (!path) return;
    void fetchFile(`${path}/publishing/${language === 'en' ? 'manual_en' : 'manual'}/package.json`).then(file => {
      const data = JSON.parse(file.content || '') as PublishKit;
      const ratios = data.platforms?.length ? data.platforms.map(platform => platform.cover_ratio) : ['4:3', '3:4'];
      if (data.schema_version !== 1 || !data.video?.path || !data.title || !Array.isArray(data.covers)
        || !ratios.every(ratio => data.covers.some(cover => cover.ratio === ratio))) {
        throw new Error(`发布资料不完整：需要定版视频和 ${ratios.join('、')} 封面。`);
      }
      if (active) { setKit(data); setPlatformId(data.platforms?.find(item => item.id === requestedPlatform)?.id || data.platforms?.[0]?.id || ''); }
    }).catch(reason => { if (active) setError(reason instanceof Error ? reason.message : String(reason)); });
    return () => { active = false; };
  }, [path, language, requestedPlatform]);
  if (!path) return <div className="publish-kit-page"><h1>手动发布资料</h1><p>请使用 /publish?path=作品目录 打开本期资料。</p></div>;
  if (error) return <div className="publish-kit-page"><h1>手动发布资料</h1><p role="alert">{error}</p></div>;
  if (!kit) return <div className="publish-kit-page" role="status">正在加载发布资料…</div>;
  const platform = kit.platforms?.find(item => item.id === platformId);
  const title = platform?.title ?? kit.title;
  const topics = (platform?.topics ?? kit.topics).map(topic => `#${topic}`).join(' ');
  const complete = `${platform?.description ?? kit.description}\n\n${topics}`;
  const settings = platform?.settings ?? kit.settings;
  const steps = platform?.steps ?? kit.steps;
  const chapters = platform?.chapters ?? kit.chapters;
  const textDownload = [platform?.name || '', '标题', title, '\n完整简介与话题', complete,
    ...(platform?.playlist ? ['\nPlaylist', platform.playlist.title, platform.playlist.description || ''] : []),
    ...(platform?.tags ? ['\n标签', platform.tags.join(', ')] : []),
    ...(platform?.comment ? ['\n首条评论', platform.comment] : []), '\n发布设置',
    ...settings.map(setting => `${setting.label}：${setting.value}`), '\n可选视频章节', chapters,
    '\n参考来源', ...kit.sources.map(source => `${source.title}\n${source.url}`)].join('\n');
  return <div className="publish-kit-page">
    <header className="publish-kit-header"><div><p className="publish-kit-eyebrow">{kit.platforms?.map(item => item.name).join(' / ') || '抖音'} · 手动发布资料包</p>
      <h1>{kit.name}</h1><p>{kit.version} · {kit.video.duration} · {kit.video.resolution} · {kit.video.size}</p></div>
      <span className="publish-kit-badge">{kit.status_label || '已定版 · 待手动发布'}</span></header>
    <p className="publish-kit-intro">下载视频和封面，{kit.platforms?.length ? '按平台切换并复制下方文案，手动完成发布' : '复制下方文案，在抖音 App 完成发布'}。当前账号：{kit.account}。</p>
    <div className="publish-kit-actions"><a className="publish-kit-primary" href={mediaUrl(kit.video.path)} download={kit.video.filename}>下载{kit.video_label || '定版视频'}</a>
      <a href={`data:text/plain;charset=utf-8,${encodeURIComponent('\uFEFF' + textDownload)}`} download={`${platform?.name || '抖音'}发布文案.txt`}>下载完整文案 TXT</a>
      {kit.attachments?.map(item => <a key={item.path} href={item.content === undefined ? mediaUrl(item.path) : `data:text/plain;charset=utf-8,${encodeURIComponent(item.content)}`} download={item.filename}>{item.label}</a>)}
      <a href={kit.preview_url || `/episode-preview?path=${encodeURIComponent(path)}`}>打开整集预览</a></div>
    <section className="publish-kit-panel"><h2>{kit.covers.length > 1 ? '双比例封面' : '封面素材'}</h2><p>{kit.cover_note || '横封面填 4:3，竖封面填 3:4；两张已分别构图，可直接使用。'}</p>
      <div className="publish-kit-covers">{kit.covers.map(cover => <article key={cover.ratio}>
        <a href={mediaUrl(cover.path)} target="_blank" rel="noreferrer" aria-label={`查看${cover.label}`}>
          <img src={mediaUrl(cover.path)} alt={`${cover.label}，${cover.ratio}`} style={{ aspectRatio: cover.ratio.replace(':', '/') }} /></a>
        <div className="publish-kit-cover-footer"><div><h3>{cover.label} · {cover.ratio}</h3><p>{cover.width} × {cover.height} px</p></div>
          <a href={mediaUrl(cover.path)} download={cover.filename}>下载{cover.label}</a></div>
      </article>)}</div>
    </section>
    {!!kit.platforms?.length && <nav className="publish-kit-platforms" aria-label="发布平台">{kit.platforms.map(item =>
      <button key={item.id} type="button" aria-pressed={platformId === item.id} onClick={() => setPlatformId(item.id)}>{item.name}</button>
    )}</nav>}
    <div className="publish-kit-columns"><div>
      <h2>{platform?.name ? `${platform.name} 发布文案` : '发布文案'}</h2><CopyField label="标题" value={title} rows={2} />
      {platform?.playlist && <CopyField label="播放列表名称" value={platform.playlist.title} rows={1} />}
      {platform?.playlist?.description && <CopyField label="播放列表简介" value={platform.playlist.description} rows={4} />}
      <CopyField label="完整简介与话题" value={complete} rows={10} />
      <CopyField label="话题" value={topics} rows={2} />
      {platform?.tags && <CopyField label="标签" value={platform.tags.join(', ')} rows={3} />}
      {platform?.comment && <CopyField label="首条评论（手动发布）" value={platform.comment} rows={3} />}
      {chapters && <details className="publish-kit-panel"><summary>可选：视频章节</summary><CopyField label="章节" value={chapters} rows={8} /></details>}
    </div><aside className="publish-kit-panel"><h2>发布时这样填写</h2>
      <dl>{settings.map(setting => <div key={setting.label}><dt>{setting.label}</dt><dd>{setting.value}</dd></div>)}</dl>
      <h3>手动操作顺序</h3><ol>{steps.map(step => <li key={step}>{step}</li>)}</ol>
      <p className="publish-kit-note">请保留视频现有音轨，是否添加音乐以本期资料说明为准。</p>
    </aside></div>
    <section className="publish-kit-panel"><h2>{kit.video_label || '定版视频'}</h2><video controls preload="metadata" src={mediaUrl(kit.video.path)} />
      <details><summary>参考来源</summary><ul>{kit.sources.map(source => <li key={source.url}><a href={source.url} target="_blank" rel="noreferrer">{source.title}</a></li>)}</ul></details>
    </section>
  </div>;
}
