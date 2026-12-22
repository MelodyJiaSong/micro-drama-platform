import { fireEvent, render, screen, waitFor } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { PublisherPage } from '../src/components/PublisherPage';

afterEach(() => vi.restoreAllMocks());
describe('发布中心', () => {
  it('renders persisted tasks without executing them', async () => {
    const fetcher = vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify([
      { id: 'task1', platform: 'youtube', action: 'upload', state: 'completed', payload: { metadata: { title: '第一集' } }, result: { url: 'https://youtu.be/mock' } },
    ]), { status: 200 }));
    render(<PublisherPage />);
    await screen.findByText('第一集');
    expect(screen.getByRole('link', { name: '查看视频' })).toHaveAttribute('href', 'https://youtu.be/mock');
    expect(fetcher.mock.calls.every(call => call[1]?.method !== 'POST')).toBe(true);
  });
  it('shows service disconnection', async () => {
    vi.spyOn(globalThis, 'fetch').mockResolvedValue(new Response(JSON.stringify({ detail: '发布服务未连接' }), { status: 503 }));
    render(<PublisherPage />);
    expect(await screen.findByRole('alert')).toHaveTextContent('发布服务未连接');
  });
  it('prepares analytics and requires a separate execute click', async () => {
    const task = { id: 'report1', platform: 'youtube', action: 'analytics', state: 'prepared', payload: {}, result: {} };
    const fetcher = vi.spyOn(globalThis, 'fetch').mockImplementation(async (url, options) => {
      if (String(url).endsWith('actions')) return new Response(JSON.stringify(task));
      if (options?.method === 'POST') return new Response(JSON.stringify({ ...task, state: 'running' }));
      return new Response(JSON.stringify([]));
    });
    render(<PublisherPage />);
    fireEvent.click(screen.getByRole('button', { name: '准备近 28 天频道报告' }));
    await screen.findByRole('button', { name: '读取频道数据' });
    expect(fetcher.mock.calls.filter(c => String(c[0]).includes('/execute'))).toHaveLength(0);
    fireEvent.click(screen.getByRole('button', { name: '读取频道数据' }));
    await waitFor(() => expect(fetcher.mock.calls.filter(c => String(c[0]).includes('/execute'))).toHaveLength(1));
  });
});
