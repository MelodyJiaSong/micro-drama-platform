import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { PublishKitPage, type PublishKit } from '../src/components/PublishKitPage';

const data: PublishKit = {
  schema_version: 1, name: '血脂', version: '中文定版 v9', account: 'E世界', title: 'LDL偏高，血管里发生了什么？',
  description: '本视频仅为科普知识，不构成医疗建议。', topics: ['科普', '血脂'],
  video: { path: 'ai_videos/edu_videos/a/t01/final/video.mp4', filename: 'video.mp4', duration: '6分47秒', resolution: '720p', size: '128.5MB' },
  covers: [
    { label: '横版封面', ratio: '4:3', width: 1440, height: 1080, path: 'ai_videos/edu_videos/a/t01/h.png', filename: 'cover-4x3.png' },
    { label: '竖版封面', ratio: '3:4', width: 1080, height: 1440, path: 'ai_videos/edu_videos/a/t01/v.png', filename: 'cover-3x4.png' },
  ],
  settings: [{ label: '自主声明', value: '内容由AI生成' }], steps: ['下载并上传视频', '核对后手动点击发布'],
  sources: [], chapters: '00:00 开场', text_file: 'ai_videos/edu_videos/a/t01/publishing/manual/publish.txt',
};
const show = (url = '/publish?path=ai_videos%2Fedu_videos%2Fa%2Ft01'): void => { render(<MemoryRouter initialEntries={[url]}><PublishKitPage /></MemoryRouter>); };
const english: PublishKit = {
  ...data, name: 'Inside an Artery', title: 'High LDL?', preview_url: '/episode-preview?path=ai_videos%2Fedu_videos%2Fa%2Ft01&lang=en',
  covers: [
    { label: 'YouTube thumbnail', ratio: '16:9', width: 1280, height: 720, path: 'ai_videos/edu_videos/a/t01/y.jpg', filename: 'youtube.jpg' },
    { label: 'TikTok cover', ratio: '9:16', width: 1080, height: 1920, path: 'ai_videos/edu_videos/a/t01/t.jpg', filename: 'tiktok.jpg' },
  ],
  platforms: [
    { id: 'tiktok', name: 'TikTok', cover_ratio: '9:16', title: 'High LDL? Look inside.', description: 'Educational only. Not medical advice.', topics: ['LDL'], settings: [{ label: 'AI-generated content', value: 'On' }], steps: ['Upload manually'], chapters: '' },
    { id: 'youtube', name: 'YouTube', cover_ratio: '16:9', title: 'What happens inside your arteries?', description: 'A journey inside an artery.\n\n00:00 Blood test\n00:33 LDL', topics: ['Cholesterol'], settings: [{ label: 'Language', value: 'English' }], steps: ['Upload in Studio'], chapters: '00:00 Blood test\n00:33 LDL', tags: ['LDL cholesterol', 'statins'], comment: 'What would you like explained next?' },
  ],
};
afterEach(() => { cleanup(); vi.restoreAllMocks(); });

describe('手动发布资料页', () => {
  it('shows a preparation status without claiming final approval', async () => {
    const draft = { ...data, status_label: '资料已备 · 待发布前核验', video_label: '当前视频' };
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify({ content: JSON.stringify(draft) })));
    show();
    expect(await screen.findByText(draft.status_label)).toBeInTheDocument();
    expect(screen.getByRole('link', { name: '下载当前视频' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: '当前视频' })).toBeInTheDocument();
    expect(screen.queryByText('已定版 · 待手动发布')).not.toBeInTheDocument();
  });
  it('loads the episode package, downloads both ratios and copies complete text without platform writes', async () => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify({ content: JSON.stringify(data) })));
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    show();
    await screen.findByRole('heading', { name: '血脂', level: 1 });
    expect(fetcher.mock.calls[0][0]).toContain('publishing%2Fmanual%2Fpackage.json');
    expect(screen.getByRole('link', { name: '下载横版封面' })).toHaveAttribute('download', 'cover-4x3.png');
    expect(screen.getByRole('link', { name: '下载竖版封面' })).toHaveAttribute('download', 'cover-3x4.png');
    expect(screen.getByRole('link', { name: '下载定版视频' })).toHaveAttribute('download', 'video.mp4');
    expect(decodeURIComponent(screen.getByRole('link', { name: '下载完整文案 TXT' }).getAttribute('href') || '')).toContain(data.description);
    expect(screen.getByLabelText('标题')).toHaveValue(data.title);
    fireEvent.click(screen.getByRole('button', { name: '复制完整简介与话题' }));
    await waitFor(() => expect(writeText).toHaveBeenCalledWith(data.description + '\n\n#科普 #血脂'));
    expect(fetcher.mock.calls.every(call => call[1]?.method === 'GET')).toBe(true);
    expect(screen.queryByRole('button', { name: '发布' })).not.toBeInTheDocument();
  });
  it('reports a missing second ratio instead of handing over an incomplete cover package', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify({ content: JSON.stringify({ ...data, covers: data.covers.slice(0, 1) }) })));
    show();
    expect(await screen.findByRole('alert')).toHaveTextContent('4:3、3:4');
    expect(screen.queryByRole('link', { name: '下载定版视频' })).not.toBeInTheDocument();
  });
  it('loads English assets and switches the complete platform copy and settings without platform writes', async () => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify({ content: JSON.stringify(english) })));
    const writeText = vi.fn().mockResolvedValue(undefined);
    Object.defineProperty(navigator, 'clipboard', { configurable: true, value: { writeText } });
    show('/publish?path=ai_videos%2Fedu_videos%2Fa%2Ft01&lang=en');
    await screen.findByRole('heading', { name: 'Inside an Artery', level: 1 });
    expect(fetcher.mock.calls[0][0]).toContain('publishing%2Fmanual_en%2Fpackage.json');
    expect(screen.getByLabelText('标题')).toHaveValue(english.platforms![0].title);
    expect(screen.getByRole('link', { name: '打开整集预览' })).toHaveAttribute('href', english.preview_url);
    expect(screen.getByRole('link', { name: '下载YouTube thumbnail' })).toHaveAttribute('download', 'youtube.jpg');
    fireEvent.click(screen.getByRole('button', { name: 'YouTube' }));
    expect(screen.getByLabelText('标题')).toHaveValue(english.platforms![1].title);
    expect(screen.getByLabelText('标签')).toHaveValue('LDL cholesterol, statins');
    expect(screen.getByText('English')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: '复制完整简介与话题' }));
    await waitFor(() => expect(writeText).toHaveBeenCalledWith(english.platforms![1].description + '\n\n#Cholesterol'));
    expect(decodeURIComponent(screen.getByRole('link', { name: '下载完整文案 TXT' }).getAttribute('href') || '')).toContain('What would you like explained next?');
    fireEvent.click(screen.getByRole('button', { name: 'TikTok' }));
    expect(screen.getByLabelText('标题')).toHaveValue(english.platforms![0].title);
    expect(screen.queryByLabelText('标签')).not.toBeInTheDocument();
    expect(fetcher.mock.calls.every(call => call[1]?.method === 'GET')).toBe(true);
  });
  it('rejects a dual-platform package when the TikTok cover is missing', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify({ content: JSON.stringify({ ...english, covers: english.covers.slice(0, 1) }) })));
    show('/publish?path=ai_videos%2Fedu_videos%2Fa%2Ft01&lang=en');
    expect(await screen.findByRole('alert')).toHaveTextContent('9:16');
    expect(screen.queryByRole('link', { name: '下载定版视频' })).not.toBeInTheDocument();
  });
  it('opens the platform selected in a shared page URL', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify({ content: JSON.stringify(english) })));
    show('/publish?path=ai_videos%2Fedu_videos%2Fa%2Ft01&lang=en&platform=youtube');
    await screen.findByRole('heading', { name: 'Inside an Artery', level: 1 });
    expect(screen.getByLabelText('标题')).toHaveValue(english.platforms![1].title);
    expect(screen.getByRole('button', { name: 'YouTube' })).toHaveAttribute('aria-pressed', 'true');
  });
});
