import { navigationLabel } from "../lib/navigationLabel";
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import type { TreeNode, TreeNodeType } from "../types";
import { ResearchNav } from "./ResearchNav";
import { TransientNav } from "./TransientNav";
import { ReviewNav } from "./ReviewNav";
import { EvalSuiteNav } from "./evals/EvalSuiteNav";
import { workflowNavigation } from "../lib/workflowData";
import { PUBLIC_ASSETS_PATH, PUBLIC_DIR, PUBLIC_INDEX, PUBLIC_RECORDS, SHARED_ROOT, followPublicAttachment, loadPublicAssets, publicAncestors, publicSelection, publicTree, type PublicCatalog } from "../lib/publicAssets";
import { useFileChanges } from "../lib/fileEvents";
import { islandGallery, selectedNode } from "../lib/continuity";
import { useGlobalWorkflow } from "./GlobalWorkflowContext";
import { ObsoleteBadge } from "./ObsoleteBadge";
import { DemoFinalBadge } from "./DemoFinalBadge";
import { useDemoStatus } from "../lib/demoStatus";

export type PageLifetime = "permanent" | "transient";
// These routes have fixed controls outside the project tree. Other permanent
// destinations must have a selectable entry in the tree itself.
const fixedPages = new Set([PUBLIC_ASSETS_PATH, "/evals", "/review-run"]);

/** Node types that open a file in the reader when clicked. One source — adding
 * a leaf type (e.g. `model` for .glb) must not mean editing five predicates. */
const FILE_LEAF_TYPES: ReadonlySet<TreeNodeType> = new Set<TreeNodeType>([
  "file", "image", "video", "audio", "pdf", "model",
]);
/** Plus the episode-workflow leaves, which open a module page and never expand. */
const LEAF_TYPES: ReadonlySet<TreeNodeType> = new Set<TreeNodeType>([
  ...FILE_LEAF_TYPES, "workflow",
]);
const isFileLeaf = (type: TreeNodeType): boolean => FILE_LEAF_TYPES.has(type);
const isLeafType = (type: TreeNodeType): boolean => LEAF_TYPES.has(type);
const workflowUrl = (node: TreeNode): string => `/drama?drama=${encodeURIComponent(node.drama_path!)}&module=${node.workflow_module}&episode=${node.workflow_episode}`;

export interface SidebarProps {
  onNavigationTarget?: (element: HTMLDivElement | null) => void;
  onPageLifetime?: (value: PageLifetime) => void;
  tree: TreeNode | null;
  currentPath: string;
  onSelect: (path: string) => void;
  loadError?: string | null;
  /** Collapsed to a thin rail; tree state stays mounted so expansion survives. */
  collapsed?: boolean;
  onToggleCollapsed?: () => void;
  /** Load a `lazy` folder's contents once it is opened (follow-up 280). */
  onExpandLazy?: (path: string) => void;
  onExplore?: (path: string) => void;
}

interface FlatNode { node: TreeNode; depth: number; parentPath: string | null; }

export function Sidebar({ tree: source, currentPath, onSelect, loadError, collapsed = false, onToggleCollapsed, onExpandLazy, onExplore, onPageLifetime, onNavigationTarget }: SidebarProps): JSX.Element {
  const navigate = useNavigate();
  const location = useLocation();
  function visit(href: string) {
    if (href.startsWith("/video-review/episodes/") || href === islandGallery) {
      (window.location.pathname === "/__navigation" ? window.parent : window).location.assign(href);
      return;
    }
    navigate(href);
  }
  const { catalog, error: globalError, ensure } = useGlobalWorkflow();
  const workflowTree = useMemo(() => workflowNavigation(catalog), [catalog]);
  const selection = new URLSearchParams(location.search);
  const treeRef = useRef<HTMLDivElement>(null);
  const [expanded, setExpanded] = useState<Record<string, boolean>>({});
  const [focusedPath, setFocusedPath] = useState<string | null>(null);
  const [library, setLibrary] = useState<PublicCatalog|null>(null);
  const sharedTree = useMemo(() => publicTree(library), [library]);
  const [collapseVersion, collapseAllGroups] = useState(0);
  // The API envelope and its AI Videos section both have an empty path.
  // Give the visible section one stable identity for expansion, focus and deep links.
  const tree = useMemo<TreeNode>(() => {
    const roots = source?.type === "section" && !source.path ? source.children ?? [] : source ? [source] : [];
    const children = roots.flatMap(node =>
      node.path === "ai_videos" || (node.type === "section" && node.name === "AI Videos")
        ? node.children ?? [] : [node]);
    return { type: "section", path: "ai_videos", name: "AI Videos",
      children: [sharedTree, ...children.filter(node => node.path !== PUBLIC_DIR && node.path !== SHARED_ROOT)] };
  }, [source, sharedTree]);
  const inLibrary = location.pathname === PUBLIC_ASSETS_PATH;
  const sharedPath = inLibrary ? publicSelection(location.search,location.hash) : "";
  const loadLibrary = inLibrary || !!expanded[PUBLIC_DIR];
  const [revision, refreshCatalog] = useState(0);
  useFileChanges(loadLibrary ? PUBLIC_INDEX : null, () => refreshCatalog(v=>v+1), 700);
  useEffect(() => {
    if (!loadLibrary) return;
    let live = true;
    loadPublicAssets().then(data => { if (live) setLibrary(data); },
      () => { if (live) setLibrary(null); }); // The page provides explicit retry and diagnostics.
    return () => { live = false; };
  }, [loadLibrary, revision]);
  useEffect(() => {
    if (!sharedPath) return;
    const parents = publicAncestors(sharedTree,sharedPath);
    setExpanded(prev => ({...prev, ai_videos: true, [PUBLIC_DIR]: true,
      ...Object.fromEntries(parents.map(path=>[path,true]))}));
  }, [sharedPath, sharedTree]);

  useEffect(() => {
    const accum: Record<string, boolean> = {};
    const walk = (node: TreeNode): void => {
      if (isLeafType(node.type)) return;
      if (node.path) accum[node.path] = false;
      for (const c of node.children ?? []) walk(c);
    };
    walk(workflowTree);
    if (tree) walk(tree);
    setExpanded((prev) => ({ ...accum, ...prev }));
  }, [tree, workflowTree]);

  useEffect(() => {
    if (expanded[workflowTree.path] || location.pathname.startsWith(workflowTree.path)) ensure?.();
  }, [expanded, workflowTree.path, location.pathname, ensure]);

  const lastReviewNode = useRef("");
  useEffect(() => {
    let active = "";
    const opened: Record<string, boolean> = {};
    const query = new URLSearchParams(location.search);
    if (query.get("drama") || (location.pathname === "/episode-preview" && query.get("path")?.startsWith("ai_videos/")) ||
        location.pathname === "/research" || location.pathname === "/deleted") opened.ai_videos = true;
    let permanent = fixedPages.has(location.pathname) || location.pathname.startsWith("/evals/");
    const walk = (node: TreeNode, ancestors: string[]): boolean => {
      // A real file can sit below virtual folders such as the registered character library.
      const matches = selectedNode(node, location.pathname, location.search) ||
        (!!currentPath && node.path === currentPath && (node.navigation_href?.startsWith("/file/") ||
          (isFileLeaf(node.type) && !node.navigation_href)));
      if (!permanent && node.lifetime !== "transient") {
        permanent = matches ||
          (location.pathname === "/deleted" && node.path === "ai_videos/_deleted") ||
          (location.pathname === "/drama" && (
            (node.is_drama === true && node.path === query.get("drama") && !query.has("deck") && !query.has("module") && !query.has("manage")) ||
            (node.type === "workflow" && node.drama_path === query.get("drama") &&
              node.workflow_module === query.get("module") && node.workflow_episode === (query.get("episode") || "ep01"))));
      }
      if (matches) {
        active = node.path;
        for (const path of ancestors) opened[path] = true;
        if (node.children?.length) opened[node.path] = true;
      }
      let descendantMatches = false;
      for (const child of node.children ?? []) descendantMatches = walk(child, [...ancestors, node.path]) || descendantMatches;
      return matches || descendantMatches;
    };
    walk(workflowTree, []);
    walk(tree, []);
    onPageLifetime?.(permanent ? "permanent" : "transient");
    // Collapse unrelated branches within this review tree only on an explicit change of selection.
    // Refreshing a file or advancing playback must leave manually opened folders alone.
    const marker = "/stages/continuity/";
    const prefix = active.includes(marker) && active !== lastReviewNode.current
      ? active.slice(0, active.indexOf(marker) + marker.length) : "";
    lastReviewNode.current = active;
    setExpanded(prev => {
      const next = { ...prev, ...opened };
      if (prefix) for (const key of Object.keys(prev)) {
        if (key.startsWith(prefix) && !opened[key]) next[key] = false;
      }
      return next;
    });
  }, [location.pathname, location.search, workflowTree, tree, currentPath, onPageLifetime]);

  useEffect(() => {
    if (!currentPath) return;
    const parts = currentPath.split("/").slice(0, -1);
    const accum: Record<string, boolean> = {};
    let acc = "";
    for (const p of parts) {
      acc = acc ? `${acc}/${p}` : p;
      accum[acc] = true;
    }
    setExpanded((prev) => ({ ...prev, ...accum }));
  }, [currentPath]);

  // An opened folder that is still a lazy stub — opened by a click, a keyboard
  // toggle or the auto-expansion to the current page — gets its contents loaded.
  useEffect(() => {
    if (!onExpandLazy) return;
    const walk = (node: TreeNode): void => {
      if (expanded[node.path]) {
        if (node.lazy && node.path !== PUBLIC_DIR) onExpandLazy(node.lazy_path ?? node.path);
        if (/\/stages\/continuity\/research$/.test(node.path)) onExplore?.(node.path);
      }
      for (const child of node.children ?? []) walk(child);
    };
    walk(tree);
  }, [tree, expanded, onExpandLazy, onExplore]);

  useEffect(() => {
    const handler = (event: KeyboardEvent): void => {
      if ((event.ctrlKey || event.metaKey) && event.shiftKey && (event.key === "E" || event.key === "e")) {
        event.preventDefault();
        if (collapsed) { onToggleCollapsed?.(); return; }
        const root = treeRef.current;
        if (!root) return;
        const first = root.querySelector<HTMLElement>('[role="treeitem"]');
        if (first) {
          first.focus();
          const path = first.getAttribute("data-path");
          if (path) setFocusedPath(path);
        }
      }
    };
    window.addEventListener("keydown", handler);
    return () => window.removeEventListener("keydown", handler);
  }, [collapsed, onToggleCollapsed]);

  const flat = useMemo<FlatNode[]>(() => {
    const out: FlatNode[] = [];
    const walk = (node: TreeNode, depth: number, parentPath: string | null): void => {
      out.push({ node, depth, parentPath });
      if (!expanded[node.path]) return;
      for (const child of node.children ?? []) walk(child, depth + 1, node.path);
    };
    walk(workflowTree, 0, null);
    walk(tree, 0, null);
    return out;
  }, [tree, expanded, workflowTree]);

  const demoStatus = useDemoStatus(flat.some(item => item.node.path.includes("/characters/") && item.node.type === "directory"));
  const shown = useRef("");
  useEffect(() => {
    const route = location.pathname + location.search;
    if (collapsed) { shown.current = ""; return; }
    const characterFile = currentPath.startsWith("ai_videos/xianjian_retake/2_世界观人设/") ||
      PUBLIC_RECORDS.some(node=>node.path===currentPath);
    if (!characterFile && !inLibrary && !/^(?:\/(?:asset-library|map-regions|shop-items|game-capture|storyboard-preview|episode-preview)|\/drama\?)/.test(route)) {
      shown.current = "";
      return;
    }
    const root = treeRef.current;
    if (!root) return;
    // The open file can be selected before the character subtree arrives.
    // A highlighted ancestor must not consume the file's first scroll.
    const reveal = (force = false) => {
      const selected = root.querySelector<HTMLElement>(".tree-active");
      if (!selected || (characterFile && selected.dataset.path !== currentPath)) return;
      const key = JSON.stringify([route, selected.dataset.path, selected.offsetTop, selected.offsetHeight]);
      if (!force && shown.current === key) return;
      const bounds = selected.getBoundingClientRect();
      const sidebar = selected.closest(".sidebar")?.getBoundingClientRect();
      if (!bounds.height || !sidebar?.height) return;
      shown.current = key;
      if (bounds.top < Math.max(0,sidebar.top) + 14 || bounds.bottom > Math.min(window.innerHeight,sidebar.bottom) - 14)
        selected.scrollIntoView?.({ block: "center", inline: "nearest" });
    };
    if (typeof requestAnimationFrame === "undefined") return reveal();
    const frame = requestAnimationFrame(() => reveal());
    const resize = () => reveal(true);
    const observer = typeof ResizeObserver === "undefined" ? null : new ResizeObserver(() => reveal());
    observer?.observe(root);
    window.addEventListener("resize", resize);
    return () => {
      cancelAnimationFrame(frame);
      observer?.disconnect();
      window.removeEventListener("resize", resize);
    };
  }, [flat, location, collapsed, inLibrary, currentPath]);

  const toggle = useCallback((path: string) => {
    setExpanded((prev) => ({ ...prev, [path]: !prev[path] }));
  }, []);

  const onCollapseAll = useCallback(() => {
    const accum: Record<string, boolean> = {};
    const walk = (node: TreeNode): void => {
      if (isLeafType(node.type)) return;
      if (node.path) accum[node.path] = false;
      for (const c of node.children ?? []) walk(c);
    };
    walk(workflowTree);
    if (tree) walk(tree);
    collapseAllGroups(version => version + 1);
    setExpanded(accum);
    setFocusedPath(null);
  }, [tree, workflowTree]);

  const onItemKeyDown = (event: React.KeyboardEvent<HTMLDivElement>, item: FlatNode): void => {
    const items = flat;
    const index = items.findIndex((i) => i.node.path === item.node.path);
    const isLeaf = isFileLeaf(item.node.type) || ((item.node.children ?? []).length === 0 && !item.node.lazy);
    const isOpen = expanded[item.node.path] === true;
    if (event.key === "ArrowDown") {
      event.preventDefault();
      const next = items[index + 1];
      if (next) focusByPath(treeRef.current, next.node.path, setFocusedPath);
    } else if (event.key === "ArrowUp") {
      event.preventDefault();
      const prev = items[index - 1];
      if (prev) focusByPath(treeRef.current, prev.node.path, setFocusedPath);
    } else if (event.key === "ArrowRight") {
      event.preventDefault();
      if (!isLeaf && !isOpen) toggle(item.node.path);
    } else if (event.key === "ArrowLeft") {
      event.preventDefault();
      if (!isLeaf && isOpen) toggle(item.node.path);
      else if (item.parentPath) focusByPath(treeRef.current, item.parentPath, setFocusedPath);
    } else if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      if (item.node.navigation_href) {
        if (followPublicAttachment(item.node)) return;
        visit(item.node.navigation_href);
        if (!isLeaf && (!isOpen || !item.node.path.includes("/stages/continuity/"))) toggle(item.node.path);
      }
      else if (item.node.type === "workflow") navigate(workflowUrl(item.node));
      else if (isFileLeaf(item.node.type)) onSelect(item.node.path);
      else toggle(item.node.path);
    }
  };

  if (collapsed) {
    return (
      <nav className="sidebar sidebar-collapsed" aria-label="File tree">
        <button
          type="button"
          className="sidebar-collapse-all"
          aria-label="展开导航"
          aria-expanded={false}
          title="展开导航 · Expand sidebar (Ctrl+Shift+E)"
          onClick={onToggleCollapsed}
        >
          »
        </button>
      </nav>
    );
  }

  return (
    <nav className="sidebar" aria-label="File tree">
      <div className="sidebar-controls">
        <button type="button" className="sidebar-collapse-all" aria-label="折叠全部"
          title="折叠全部 · Collapse all folders" onClick={onCollapseAll}>⊟</button>
        {onToggleCollapsed && <button type="button" className="sidebar-collapse-all" aria-label="收起导航"
          aria-expanded={true} title="收起导航 · Collapse sidebar" onClick={onToggleCollapsed}>«</button>}
      </div>
      <EvalSuiteNav collapseVersion={collapseVersion} />
      {globalError ? <p role="status" className="sidebar-toast sidebar-toast-err">全局目录加载失败，可在工作流页刷新。</p> : null}
      {/* 审查单是导航里的一个类（follow-up 333）：剧 → 集 → 每轮审查单。 */}
      <ReviewNav collapseVersion={collapseVersion} />
      <div ref={treeRef} role="tree" aria-label="File tree" className="tree">
        {flat.map((item) => {
          const isLeaf = isLeafType(item.node.type);
          const hasChildren = (item.node.children ?? []).length > 0 || item.node.lazy === true;
          const isOpen = expanded[item.node.path] === true;
          const isActive = inLibrary ? item.node.path === sharedPath : selectedNode(item.node, location.pathname, location.search) || (Boolean(currentPath) && currentPath === item.node.path) || (item.node.type === "workflow" && location.pathname === "/drama"
            && !selection.has("deck") && !selection.has("manage") && selection.get("drama") === item.node.drama_path && (selection.get("module") || "story") === item.node.workflow_module
            && (selection.get("episode") || "ep01") === item.node.workflow_episode && !selection.get("scene") && !selection.get("shot"));
          const isFocused = focusedPath === item.node.path;
          const shared=item.node.path.startsWith(PUBLIC_DIR+"/");
          const inset=shared?Math.min(98,8+Math.min(item.depth,3)*14+Math.max(0,item.depth-3)*8):8+item.depth*14;
          const dramaPathParts = item.node.path ? item.node.path.split("/") : [];
          const isAiVideoChild = item.node.type === "directory" && dramaPathParts.length === 2 && dramaPathParts[0] === "ai_videos";
          // A drama root is 2 segments when flat and 3 inside a series — the
          // backend flags it so the sidebar never has to guess from depth.
          const isDrama = item.node.is_drama === true;
          const isDeletedRoot = isAiVideoChild && dramaPathParts[1] === "_deleted";
          const isResearchRoot = isAiVideoChild && dramaPathParts[1] === "_research";
          const treeItem = (
            <div
              // Link leaves carry their TARGET as `path`, and several blocks can
              // link one library asset — the manifest path is what is unique.
              key={item.node.link_at || item.node.path || item.node.name}
              role="treeitem"
              tabIndex={isFocused || (focusedPath === null && item === flat[0]) ? 0 : -1}
              data-path={item.node.path}
              data-nav-root={item.depth === 0 ? item.node.name : undefined}
              data-page-lifetime={isLeaf || item.node.navigation_href || isDrama
                ? (item.node.lifetime === "transient" ? "transient" : "permanent") : undefined}
              title={shared?item.node.name:item.node.path.includes("/stages/continuity/game/") ? navigationLabel(item.node.name, item.node.path) : undefined}
              aria-level={item.depth + 1}
              aria-expanded={isLeaf ? undefined : isOpen}
              aria-selected={isActive}
              className={["tree-item", isLeaf ? "tree-leaf" : "tree-branch", isActive ? "tree-active" : ""].filter(Boolean).join(" ")}
              style={{ paddingLeft: `${inset}px` }}
              onFocus={() => setFocusedPath(item.node.path)}
              onKeyDown={(e) => onItemKeyDown(e, item)}
              onClick={(e) => {
                e.stopPropagation();
                if (item.node.navigation_href) {
                  if (followPublicAttachment(item.node)) return;
                  visit(item.node.navigation_href);
                  if (hasChildren && (!isOpen || !item.node.path.includes("/stages/continuity/"))) toggle(item.node.path);
                  return;
                }
                if (item.node.type === "workflow") { navigate(workflowUrl(item.node)); return; }
                if (isLeaf) { onSelect(item.node.path); return; }
                // A drama node does double duty: open its main page on the right
                // AND toggle the dropdown (per follow-up — "不仅是 dropdown"). The
                // research library folder likewise opens its own main page.
                if (isDrama) navigate(`/drama?drama=${encodeURIComponent(item.node.path)}`);
                else if (isResearchRoot) navigate("/research");
                if (hasChildren) toggle(item.node.path);
              }}
            >
              {!isLeaf && hasChildren ? (
                <button type="button" className="tree-disclosure" aria-label={isOpen ? "Collapse" : "Expand"}
                  onClick={(e) => { e.stopPropagation(); toggle(item.node.path); }}>
                  {isOpen ? "▾" : "▸"}
                </button>
              ) : item.node.navigation_href ? <span className="tree-disclosure" aria-hidden="true" /> : null}
              {item.node.is_link ? (
                <span aria-hidden="true" className="tree-icon" title={item.node.link_note ? navigationLabel(item.node.link_note) : "跨片复用的快捷链接"}>🔗</span>
              ) : null}
              {item.node.type === "image" ? <span aria-hidden="true" className="tree-icon">🖼</span> : null}
              {item.node.type === "video" ? <span aria-hidden="true" className="tree-icon">🎬</span> : null}
              {item.node.type === "audio" ? <span aria-hidden="true" className="tree-icon">🎵</span> : null}
              {item.node.type === "pdf" ? <span aria-hidden="true" className="tree-icon">📄</span> : null}
              {item.node.type === "model" ? <span aria-hidden="true" className="tree-icon" title="3D 白模 — 点开可在浏览器里转着看">🧊</span> : null}
              <span className="tree-label">{navigationLabel(item.node.display_name || item.node.name, item.node.path)}</span>
              {item.node.lifetime === "persistent" && ["0_research", "1_资产库"].includes(item.node.display_name || item.node.name) ? <small className="tree-lifetime-badge">Persistent</small> : null}
              {item.node.obsolete ? <ObsoleteBadge note={item.node.obsolete_note} /> : null}
              {item.node.type === "directory" ? <DemoFinalBadge status={demoStatus.get(item.node.path)} /> : null}
              {/* Drama-level actions (📥 导入 / 资产库) live on the drama main
                  page (DramaPage), opened by clicking the drama node. Keeps the
                  nav uncluttered. */}
              {isDeletedRoot ? (
                <button
                  type="button"
                  className="drama-rename-btn"
                  aria-label="打开回收站清理视图"
                  title="多选 + 永久删除 _deleted/ 下的 media 文件"
                  onClick={(e) => { e.stopPropagation(); navigate("/deleted"); }}
                >
                  🧹 永久清理
                </button>
              ) : null}
            </div>
          );
          // The research categories are series inside a dataset, not files, so the
          // 调研结果 › 月份 › 分类 subtree is rendered from the research API instead.
          if (isActive && (["/map-regions", "/shop-items", "/game-capture"].includes(location.pathname)
              || (location.pathname === "/drama" && selection.get("deck") === "music"))) {
            return <div key={item.node.path}>{treeItem}<div className="page-subitems" ref={onNavigationTarget} /></div>;
          }
          if (!isResearchRoot || !isOpen) return treeItem;
          return (
            <div key={item.node.path} className="research-nav-host">
              {treeItem}
              <ResearchNav depth={item.depth} />
            </div>
          );
        })}
      </div>
      <TransientNav collapseVersion={collapseVersion} />
      {loadError ? <div role="alert" className="sidebar-error">Failed to load tree: {loadError}</div>
        : !source && expanded.ai_videos ? <div className="sidebar-loading">正在读取剧目…</div> : null}
    </nav>
  );
}

function focusByPath(root: HTMLDivElement | null, path: string, setFocused: (p: string) => void): void {
  if (!root) return;
  const el = root.querySelector<HTMLElement>(`[data-path="${cssEscape(path)}"]`);
  if (el) { el.focus(); setFocused(path); }
}

function cssEscape(value: string): string {
  if (typeof CSS !== "undefined" && typeof CSS.escape === "function") return CSS.escape(value);
  return value.replace(/["\\]/g, "\\$&");
}
