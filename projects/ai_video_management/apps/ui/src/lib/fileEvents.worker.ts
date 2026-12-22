const ports = new Set<MessagePort>();
let source: EventSource | null = null;

export function connectFileEventPort(port: MessagePort): void {
  port.onmessage = (event: MessageEvent<string>) => {
    if (event.data === "subscribe") {
      ports.add(port);
      if (!source) {
        source = new EventSource("/api/events");
        source.addEventListener("change", change => {
          for (const subscriber of ports) subscriber.postMessage((change as MessageEvent<string>).data);
        });
      }
    } else if (event.data === "unsubscribe") {
      ports.delete(port);
      port.onmessage = null;
      port.close();
      if (!ports.size) {
        source?.close();
        source = null;
      }
    }
  };
  port.start();
}

self.addEventListener("connect", event => connectFileEventPort((event as MessageEvent).ports[0]));
