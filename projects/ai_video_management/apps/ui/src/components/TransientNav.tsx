import { useEffect, useMemo, useRef, useState } from "react";
import { useLocation } from "react-router-dom";

type Entry = { href: string; title: string };
type Folder = { path: string; name: string; items: Item[]; count: number };
type Item = Folder | { row: Entry; name: string };
const endpoint = "/api/navigation/transient";
const separator = " › ";

// The stored row remains the unit of navigation and removal. A plain title is a flat link.
function parts(title: string) {
  const names = title.split(separator).map(name => name.trim());
  return names.every(Boolean) ? names : [title];
}

function grouped(rows: Entry[]) {
  const root: Item[] = [];
  const folders = new Map<string, Folder>();
  for (const row of rows) {
    const names = parts(row.title);
    const leaf = names.pop()!;
    let path = "";
    let items = root;
    for (const name of names) {
      path = path ? path + separator + name : name;
      let folder = folders.get(path);
      if (!folder) {
        folder = { path, name, items: [], count: 0 };
        folders.set(path, folder);
        items.push(folder);
      }
      folder.count++;
      items = folder.items;
    }
    items.push({ row, name: leaf });
  }
  return root;
}

// Both slash-separated and encoded /file/ routes can refer to the same document.
function locationKey(href: string) {
  if (!href.startsWith("/file/")) return href;
  const match = href.match(/^([^?#]*)(.*)$/);
  try { return match ? JSON.stringify([decodeURIComponent(match[1]), match[2]]) : href; }
  catch { return href; }
}

export function TransientNav({ collapseVersion }: { collapseVersion: number }) {
  const { pathname, search, hash } = useLocation();
  const current = pathname + search + hash;
  const [open, setOpen] = useState(pathname.endsWith(".html"));
  const [expanded, setExpanded] = useState(new Set<string>());
  const [rows, setRows] = useState<Entry[]>();
  const [error, setError] = useState("");
  const [revision, refresh] = useState(0);
  const [saving, setSaving] = useState(false);
  const active = useRef<HTMLAnchorElement>(null);
  const reveal = useRef(false);
  const tree = useMemo(() => grouped(rows ?? []), [rows]);
  const selected = useMemo(() => {
    const key = locationKey(current);
    return rows?.find(row => row.href === current) ??
      rows?.find(row => locationKey(row.href) === key);
  }, [rows, current]);

  // Refreshing the registry must not undo a manual collapse.
  useEffect(() => {
    if (!selected) return;
    reveal.current = true;
    const path = parts(selected.title).slice(0, -1);
    setExpanded(prev => {
      const next = new Set(prev);
      path.forEach((_, i) => next.add(path.slice(0, i + 1).join(separator)));
      return next;
    });
    setOpen(true);
  }, [current, selected?.title, selected?.href]);
  useEffect(() => {
    if (!collapseVersion) return;
    setOpen(false);
    setExpanded(new Set());
  }, [collapseVersion]);
  useEffect(() => {
    if (open && reveal.current && active.current) {
      active.current.scrollIntoView?.({ block: "nearest" });
      reveal.current = false;
    }
  }, [open, selected?.href, expanded]);

  const shouldLoad = open || current !== "/";
  useEffect(() => {
    if (!shouldLoad) return;
    const controller = new AbortController();
    const reload = () => refresh(v => v + 1);
    window.addEventListener("focus", reload);
    setError("");
    fetch(endpoint, { cache: "no-store", signal: controller.signal })
      .then(async response => {
        if (!response.ok) throw Error();
        const data: Entry[] = await response.json();
        if (!Array.isArray(data)) throw Error();
        if (!controller.signal.aborted) setRows(data);
      }).catch(() => { if (!controller.signal.aborted) setError("读取失败"); });
    return () => { controller.abort(); window.removeEventListener("focus", reload); };
  }, [shouldLoad, revision]);

  async function remove(row: Entry) {
    setSaving(true);
    try {
      const response = await fetch(endpoint, { method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ ...row, action: "remove" }) });
      if (!response.ok) throw Error();
      setRows(await response.json());
      refresh(v => v + 1);
    } catch { setError("移除失败"); }
    finally { setSaving(false); }
  }

  function toggle(path: string) {
    setExpanded(prev => {
      const next = new Set(prev);
      if (next.has(path)) next.delete(path);
      else next.add(path);
      return next;
    });
  }
  function renderItems(items: Item[], depth = 0): JSX.Element[] {
    const style = { paddingLeft: Math.min(6, depth) * 12 + 20 };
    return items.map(item => {
      if ("items" in item) {
        const show = expanded.has(item.path);
        return <div key={item.path} className="temporary-folder">
          <button type="button" style={style} data-transient-group={item.path} title={item.path}
            aria-expanded={show} onClick={() => toggle(item.path)}>
            <span className="tree-disclosure" aria-hidden="true">{show ? "▾" : "▸"}</span>
            <span className="temporary-name">{item.name}</span>
            <span className="temporary-count" aria-hidden="true">{item.count}</span>
          </button>
          {show && renderItems(item.items, depth + 1)}
        </div>;
      }
      const { row } = item;
      return <div key={row.href} className="temporary-entry" style={style}>
        <a href={row.href} target="_top" title={row.title + "\n" + row.href} aria-label={row.title}
          ref={selected === row ? active : undefined} aria-current={selected === row ? "page" : undefined}>{item.name}</a>
        <button type="button" disabled={saving} title="仅移除导航入口" aria-label={"移除 " + row.title}
          onClick={() => void remove(row)}>×</button>
      </div>;
    });
  }

  return <section className="temporary-nav">
    <button type="button" data-nav-root="_transient" aria-expanded={open} onClick={() => setOpen(!open)}>
      <span className="tree-disclosure" aria-hidden="true">{open ? "▾" : "▸"}</span>_transient
    </button>
    {open && (error ? <button onClick={() => refresh(v => v + 1)}>{error}，重新读取</button>
      : !rows?.length ? <small>{rows ? "暂无临时页面" : "读取中…"}</small>
      : renderItems(tree))}
  </section>;
}
