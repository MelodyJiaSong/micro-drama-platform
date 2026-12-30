import { afterEach, expect, it, vi } from "vitest";
import { connectFileEventPort } from "../src/lib/fileEvents.worker";
import { subscribeFileChanges } from "../src/lib/fileEvents";

class Stream {
  static instances: Stream[] = [];
  closed = false;
  listener: ((event: MessageEvent<string>) => void) | null = null;
  constructor(public url: string) { Stream.instances.push(this); }
  addEventListener(_name: string, listener: (event: MessageEvent<string>) => void): void { this.listener = listener; }
  close(): void { this.closed = true; }
}

function subscriber() {
  const port = { onmessage: null as ((e: MessageEvent<string>) => void) | null,
    start: vi.fn(), close: vi.fn(), postMessage: vi.fn() };
  connectFileEventPort(port as unknown as MessagePort);
  const send = (data: string): void => port.onmessage?.({ data } as MessageEvent<string>);
  send("subscribe");
  return { port, send };
}

afterEach(() => { vi.unstubAllGlobals(); Stream.instances = []; });

it("fans out one stream to many tabs and releases it after the last tab leaves", () => {
  vi.stubGlobal("EventSource", Stream);
  const tabs = Array.from({ length: 8 }, subscriber);
  expect(Stream.instances).toHaveLength(1);
  const stream = Stream.instances[0];
  stream.listener?.({ data: '{"paths":["ai_videos/edu_videos/example/script.md"]}' } as MessageEvent<string>);
  for (const { port } of tabs) expect(port.postMessage).toHaveBeenCalledWith('{"paths":["ai_videos/edu_videos/example/script.md"]}');
  for (const tab of tabs.slice(0, -1)) tab.send("unsubscribe");
  expect(stream.closed).toBe(false);
  tabs.at(-1)!.send("unsubscribe");
  expect(stream.closed).toBe(true);
  for (const { port } of tabs) expect(port.close).toHaveBeenCalledOnce();
  const reopened = subscriber();
  expect(Stream.instances).toHaveLength(2);
  reopened.send("unsubscribe");
});

it("releases a page's worker port on navigation and reconnects on return", () => {
  class Shared {
    static instances: Shared[] = [];
    onerror: (() => void) | null = null;
    port = { onmessage: null as ((e: MessageEvent<string>) => void) | null,
      start: vi.fn(), close: vi.fn(), postMessage: vi.fn() };
    constructor() { Shared.instances.push(this); }
  }
  vi.stubGlobal("SharedWorker", Shared);
  const seen: string[][] = [];
  const a = subscribeFileChanges(paths => seen.push(paths));
  const b = subscribeFileChanges(() => undefined);
  expect(Shared.instances).toHaveLength(1);
  const first = Shared.instances[0].port;
  first.onmessage?.({ data: '{"paths":["ai_videos/edu_videos/example/script.md"]}' } as MessageEvent<string>);
  expect(seen).toEqual([["ai_videos/edu_videos/example/script.md"]]);
  window.dispatchEvent(new Event("pagehide"));
  expect(first.postMessage).toHaveBeenLastCalledWith("unsubscribe");
  expect(first.close).toHaveBeenCalledOnce();
  window.dispatchEvent(new Event("pageshow"));
  expect(Shared.instances).toHaveLength(2);
  Shared.instances[0].onerror?.();
  expect(Shared.instances[1].port.close).not.toHaveBeenCalled();
  a();
  expect(Shared.instances[1].port.close).not.toHaveBeenCalled();
  b();
  expect(Shared.instances[1].port.close).toHaveBeenCalledOnce();
});
