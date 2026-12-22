import { lazy, Suspense, useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Routes, Route, Navigate, useLocation, useNavigate } from "react-router-dom";
import { hasPublishedCard, legacyReview, useContinuity } from "./lib/continuity";
import { Sidebar } from "./components/Sidebar";
import { MAP_REGIONS_ROUTE } from "./lib/mapRegions";
import { GAME_CAPTURE_ROUTE } from "./lib/gameCapture";
import { SHOP_ITEMS_ROUTE } from "./lib/shopItems";
import { BASE_LAYOUT_ROUTE } from "./lib/baseLayout";
import { CHARACTER_REVIEW_ROUTE } from "./lib/characterReview";

import { HERO_PREVIEW_ROUTE } from "./lib/heroPreview";
import { RANK_PREVIEW_ROUTE } from "./lib/rankPreview";
import { DEV_PREVIEW_ROUTE } from "./lib/devPreview";
import { GROUP_PREVIEW_ROUTE } from "./lib/groupPreview";
import { EPISODE_PREVIEW_ROUTE, parseEpisodePath, STORYBOARD_PREVIEW_ROUTE } from "./lib/episodePreview";
import { SCENE_PREVIEW_ROUTE } from "./lib/sceneBoard";
import { GlobalWorkflowProvider } from "./components/GlobalWorkflowContext";
import { GLOBAL_SOURCE_PATH } from "./lib/globalWorkflow";
import { FILMING_KNOWLEDGE_PATH, GLOSSARY_PATH, OVERVIEW_PATH, WORKFLOW_PATH } from "./lib/workflowData";
import { bumpMediaCacheBuster, fetchBranch, fetchSubtree, fetchTree } from "./api";
import { collectFilePaths } from "./lib/linkResolver";
import { applyLoaded, branchPaths, lazyAncestors, lazyDirs, staleAfter, type LoadedDir } from "./lib/lazyTree";
import { subscribeFileChanges } from "./lib/fileEvents";
import { TreeLoaderContext, type TreeLoader } from "./components/TreeLoaderContext";
import type { TreeNode } from "./types";
import { PROCESS_QC_DRAMA_ROUTE, PROCESS_QC_REPO_PATH } from "./lib/processQc";
import { REVIEW_STRATEGY_PATH } from "./lib/reviewStrategy";
import { REVIEW_ITEM_ROUTE, REVIEW_RUN_ROUTE } from "./lib/reviewRun";
import { REVIEW_LAW_ROUTE } from "./lib/reviewLaw";
import { REVIEW_ISSUES_ROUTE } from "./lib/reviewV5";
import { REVIEW_CORRECTIONS_ROUTE } from "./lib/reviewCorrections";
import { TypedLocalStorage } from "./localStorage";

const Reader = lazy(() => import("./components/Reader").then(module => ({ default: module.Reader })));
const Home = lazy(() => import("./components/Home").then(module => ({ default: module.Home })));
const AssetOverviewPage = lazy(() => import("./components/AssetOverviewPage").then(module => ({ default: module.AssetOverviewPage })));
const BaseLayoutPage = lazy(() => import("./components/BaseLayoutPage").then(module => ({ default: module.BaseLayoutPage })));
const MapRegionsPage = lazy(() => import("./components/MapRegionsPage").then(module => ({ default: module.MapRegionsPage })));
const GameCapturePage = lazy(() => import("./components/gameCapture/GameCapturePage"));
const ShopItemsPage = lazy(() => import("./components/ShopItemsPage").then(module => ({ default: module.ShopItemsPage })));
const HeroPreviewPage = lazy(() => import("./components/HeroPreviewPage").then(module => ({ default: module.HeroPreviewPage })));
const RankPreviewPage = lazy(() => import("./components/RankPreviewPage").then(module => ({ default: module.RankPreviewPage })));
const GroupPreviewPage = lazy(() => import("./components/GroupPreviewPage").then(module => ({ default: module.GroupPreviewPage })));
const CharacterReviewPage = lazy(() => import("./components/CharacterReviewPage").then(module => ({ default: module.CharacterReviewPage })));
const EpisodePreviewPage = lazy(() => import("./components/EpisodePreviewPage").then(module => ({ default: module.EpisodePreviewPage })));
const StoryboardPreviewPage = lazy(() => import("./components/StoryboardPreviewPage").then(module => ({ default: module.StoryboardPreviewPage })));
const SceneBoardPage = lazy(() => import("./components/SceneBoardPage").then(module => ({ default: module.SceneBoardPage })));
const DevPreviewPage = lazy(() => import("./components/DevPreviewPage").then(module => ({ default: module.DevPreviewPage })));
const CharacterGrid = lazy(() => import("./components/CharacterGrid").then(module => ({ default: module.CharacterGrid })));
const DramaPage = lazy(() => import("./components/DramaPage").then(module => ({ default: module.DramaPage })));
const DeletedView = lazy(() => import("./components/DeletedView").then(module => ({ default: module.DeletedView })));
const WorkflowPage = lazy(() => import("./components/WorkflowPage").then(module => ({ default: module.WorkflowPage })));
const FilmingKnowledgePage = lazy(() => import("./components/FilmingKnowledgePage").then(module => ({ default: module.FilmingKnowledgePage })));
const GlossaryPage = lazy(() => import("./components/GlossaryPage").then(module => ({ default: module.GlossaryPage })));
const WorkflowMapPage = lazy(() => import("./components/WorkflowMapPage").then(module => ({ default: module.WorkflowMapPage })));
const GlobalWorkflowCategoryPage = lazy(() => import("./components/GlobalWorkflowPage").then(module => ({ default: module.GlobalWorkflowCategoryPage })));
const GlobalWorkflowGroupPage = lazy(() => import("./components/GlobalWorkflowPage").then(module => ({ default: module.GlobalWorkflowGroupPage })));
const GlobalWorkflowSourcePage = lazy(() => import("./components/GlobalWorkflowPage").then(module => ({ default: module.GlobalWorkflowSourcePage })));
const ResearchPage = lazy(() => import("./components/ResearchPage").then(module => ({ default: module.ResearchPage })));
const RequestLogsPage = lazy(() => import("./components/RequestLogsPage").then(module => ({ default: module.RequestLogsPage })));
const PublisherPage = lazy(() => import("./components/PublisherPage").then(module => ({ default: module.PublisherPage })));
const PublishKitPage = lazy(() => import("./components/PublishKitPage").then(module => ({ default: module.PublishKitPage })));
const ToolsPage = lazy(() => import("./components/ToolsPage").then(module => ({ default: module.ToolsPage })));
const EvalSuitePage = lazy(() => import("./components/evals/EvalSuitePage").then(module => ({ default: module.EvalSuitePage })));
const ProcessQcDramaPage = lazy(() => import("./components/ProcessQcPage").then(module => ({ default: module.ProcessQcDramaPage })));
const ProcessQcRepoPage = lazy(() => import("./components/ProcessQcPage").then(module => ({ default: module.ProcessQcRepoPage })));
const ReviewItemPage = lazy(() => import("./components/ReviewRunPage").then(module => ({ default: module.ReviewItemPage })));
const ReviewRunPage = lazy(() => import("./components/ReviewRunPage").then(module => ({ default: module.ReviewRunPage })));
const ReviewLawPage = lazy(() => import("./components/ReviewLawPage").then(module => ({ default: module.ReviewLawPage })));
const ReviewIssuesPage = lazy(() => import("./components/ReviewIssuesPage").then(module => ({ default: module.ReviewIssuesPage })));
const ReviewCorrectionsPage = lazy(() => import("./components/ReviewCorrectionsPage").then(module => ({ default: module.ReviewCorrectionsPage })));
const ReviewStrategyPage = lazy(() => import("./components/ReviewStrategyPage").then(module => ({ default: module.ReviewStrategyPage })));

const sidebarCollapsedStore = new TypedLocalStorage<boolean>("aivm.sidebarCollapsed", false);

export default function App(): JSX.Element {
  // Keep the project index and opened branches separate across live refreshes.
  const [base, setBase] = useState<TreeNode | null>(null);
  const [loaded, setLoaded] = useState<ReadonlyMap<string, LoadedDir>>(() => new Map());
  const location = useLocation();
  const params = new URLSearchParams(location.search);
  const target = params.get("drama") || parseEpisodePath(params.get("path") ?? "")?.dramaPath || params.get("path") || "";
  const tree = useMemo(() => base ? applyLoaded(base, loaded) : null, [base, loaded]);
  const branches = useMemo(() => branchPaths(tree), [tree]);
  const branchesRef = useRef(branches);
  branchesRef.current = branches;
  const pending = useMemo(() => [...branches].filter(dir => target === dir || target.startsWith(dir + "/")), [branches, target]);
  const preview = [EPISODE_PREVIEW_ROUTE, STORYBOARD_PREVIEW_ROUTE, GAME_CAPTURE_ROUTE].includes(location.pathname)
    || (location.pathname === "/drama" && ["", "board", "game", "frames"].includes(params.get("deck") ?? ""));
  const needsAssets = !preview && ["/assets", "/characters", "/drama"].includes(location.pathname);
  const { navigation, books, ready, remember, explore } = useContinuity(tree, needsAssets ? target : "");
  const cardReady = location.pathname === "/drama" && hasPublishedCard(books[target], params);
  const booksReady = !pending.length && (ready || cardReady || (preview && !!books[target]));
  const baseRef = useRef(base);
  baseRef.current = base;
  const loadedRef = useRef(loaded);
  loadedRef.current = loaded;
  const inflight = useRef(new Set<string>());
  const [error, setError] = useState<string | null>(null);
  const [branchError, setBranchError] = useState("");
  const [refreshKey, setRefreshKey] = useState<number>(0);
  const [sidebarCollapsed, setSidebarCollapsed] = useState<boolean>(() => sidebarCollapsedStore.read());
  const navigate = useNavigate();
  const legacy = booksReady && legacyReview(location.pathname, location.search, books);
  const libraryPage = (fallback: JSX.Element) => {
    if (legacy) return <Navigate replace to={legacy} />;
    if (!error && !booksReady && (location.pathname === GAME_CAPTURE_ROUTE ||
      (["/assets", "/characters"].includes(location.pathname) && new URLSearchParams(location.search).has("drama")) ||
      new URLSearchParams(location.search).get("path")?.startsWith("ai_videos/"))) {
      return <p role="status">正在定位剧集…</p>;
    }
    return fallback;
  };

  const loadTree = useCallback(async (bustMedia = true) => {
    // Not on live updates: a new cache-buster changes every media URL and would
    // restart a video the user is watching.
    if (bustMedia) bumpMediaCacheBuster();
    try {
      const t = await fetchTree();
      setBase(t);
      setError(null);
    } catch (err) {
      setError(err instanceof Error ? err.message : String(err));
    }
  }, []);

  const loadDir = useCallback(async (path: string, depth: number, force = false) => {
    const have = loadedRef.current.get(path);
    if (!force && have && (have.depth === 0 || (depth !== 0 && have.depth >= depth))) return;
    const key = `${path}#${depth}`;
    if (inflight.current.has(key)) return;
    inflight.current.add(key);
    const branch = depth === 1 && (!!have?.branch || branchesRef.current.has(path));
    try {
      const node = branch ? await fetchBranch(path) : await fetchSubtree(path, depth);
      if (branch) setBranchError(prev => prev === path ? "" : prev);
      setLoaded(prev => new Map(prev).set(path, {
        children: node.children ?? [], depth, branch: branch ? node : undefined,
      }));
    } catch {
      if (branch) {
        setBranchError(path);
        return;
      }
      // Gone since the stub was listed (deleted / renamed): drop it; the next tree refresh removes the stub.
      setLoaded((prev) => {
        if (!prev.has(path)) return prev;
        const next = new Map(prev);
        next.delete(path);
        return next;
      });
    } finally {
      inflight.current.delete(key);
    }
  }, []);

  // A pasted URL may target a collapsed drama or a member of a series.
  useEffect(() => {
    for (const path of pending) void loadDir(path, 1);
  }, [pending, loadDir]);

  const refreshLoaded = useCallback((dirs: readonly string[]) => {
    for (const dir of dirs) void loadDir(dir, loadedRef.current.get(dir)?.depth ?? 1, true);
  }, [loadDir]);

  useEffect(() => {
    void loadTree();
    // A save / delete / import (refreshKey) can touch any opened folder too.
    if (refreshKey) refreshLoaded([...loadedRef.current.keys()]);
  }, [loadTree, refreshKey, refreshLoaded]);

  // Live updates (follow-up 280): refetch only what a batch of changed files touches.
  // At most one base refetch runs at a time; changes that arrive meanwhile (a
  // tool writing a folder of files) fold into one more refetch after it.
  useEffect(() => {
    let pending: string[] = [];
    let timer: ReturnType<typeof setTimeout> | null = null;
    let baseBusy = false;
    let baseAgain = false;
    const refetchBase = (): void => {
      if (baseBusy) { baseAgain = true; return; }
      baseBusy = true;
      void loadTree(false).finally(() => {
        baseBusy = false;
        if (baseAgain) { baseAgain = false; setTimeout(refetchBase, 1500); }
      });
    };
    const unsubscribe = subscribeFileChanges((paths) => {
      pending = pending.concat(paths);
      if (timer) clearTimeout(timer);
      timer = setTimeout(() => {
        const batch = pending;
        pending = [];
        timer = null;
        const stale = staleAfter(baseRef.current, loadedRef.current, batch);
        if (stale.base) refetchBase();
        refreshLoaded(stale.dirs);
      }, 500);
    });
    return () => {
      if (timer) clearTimeout(timer);
      unsubscribe();
    };
  }, [loadTree, refreshLoaded]);

  const treeLoader = useMemo<TreeLoader>(() => ({
    ensureLoaded: (path, depth = 1) => { void loadDir(path, depth); },
    ensureChildrenLoaded: (node) => {
      for (const child of node?.children ?? []) if (child.lazy) void loadDir(child.lazy_path ?? child.path, 1);
    },
  }), [loadDir]);

  const knownPaths = useMemo(() => (tree ? collectFilePaths(tree) : []), [tree]);
  const unloadedDirs = useMemo(() => tree ? lazyDirs(tree) : ["ai_videos"], [tree]);

  const currentPath = useMemo<string>(() => {
    if (!location.pathname.startsWith("/file/")) return "";
    const encoded = location.pathname.slice("/file/".length);
    try {
      return decodeURIComponent(encoded);
    } catch {
      return "";
    }
  }, [location.pathname]);

  // Opening a file deep in the tree: load the lazy folders on the way to it, then
  // the file's own sub-folders (renders/, archive/, model folders) for the sibling panel.
  useEffect(() => {
    if (!currentPath || !tree) return;
    const chain = lazyAncestors(tree, currentPath);
    for (const dir of chain) void loadDir(dir, 1);
    if (chain.length) return;
    const parent = currentPath.slice(0, currentPath.lastIndexOf("/"));
    const find = (node: TreeNode): TreeNode | null => {
      if (node.path === parent && node.type === "directory") return node;
      for (const child of node.children ?? []) {
        const hit = find(child);
        if (hit) return hit;
      }
      return null;
    };
    const folder = find(tree);
    for (const child of folder?.children ?? []) if (child.lazy) void loadDir(child.lazy_path ?? child.path, 1);
  }, [currentPath, tree, loadDir]);

  const onSelect = useCallback(
    (path: string) => {
      navigate(`/file/${encodeURIComponent(path)}`);
    },
    [navigate],
  );

  const onToggleSidebar = useCallback(() => {
    setSidebarCollapsed((prev) => {
      sidebarCollapsedStore.write(!prev);
      return !prev;
    });
  }, []);

  const onSkipToMain = (e: React.MouseEvent<HTMLAnchorElement>): void => {
    e.preventDefault();
    const main = document.getElementById("main");
    if (main) {
      main.setAttribute("tabindex", "-1");
      main.focus();
    }
  };

  return (
    <GlobalWorkflowProvider><TreeLoaderContext.Provider value={treeLoader}><div className={sidebarCollapsed ? "app-root app-root-sidebar-collapsed" : "app-root"}>
      <a className="skip-link" href="#main" onClick={onSkipToMain}>
        Skip to main content
      </a>
      <Sidebar
        tree={navigation}
        currentPath={currentPath}
        onSelect={onSelect}
        loadError={error || (branchError ? "目录读取失败，请重新展开 " + branchError : null)}
        collapsed={sidebarCollapsed}
        onToggleCollapsed={onToggleSidebar}
        onExpandLazy={treeLoader.ensureLoaded}
        onExplore={explore}
      />
      <main id="main" className="main-pane" aria-label="Main content">
        <div className="a11y-live-region" aria-live="polite" id="aria-live-toast" />
        {branchError && pending.includes(branchError) && <p role="alert">
          目录读取失败。<button onClick={() => void loadDir(branchError, 1, true)}>重试</button>
        </p>}
        <Suspense fallback={<p role="status">正在加载…</p>}><Routes>
          <Route path="/tools" element={<ToolsPage />} />
          <Route path="/evals" element={<EvalSuitePage />} />
          <Route path="/evals/:module" element={<EvalSuitePage />} />
          <Route path="/evals/:module/:caseId" element={<EvalSuitePage />} />
          <Route path="/evals/*" element={<Navigate to="/evals" replace />} />
          <Route path="/publisher" element={<PublisherPage />} />
          <Route path="/publish" element={<PublishKitPage />} />
          <Route path="/request-logs" element={<RequestLogsPage />} />
          <Route path="/" element={<Home tree={tree} />} />
          <Route
            path="/file/*"
            element={<Reader knownPaths={knownPaths} unloadedDirs={unloadedDirs} onSaved={() => setRefreshKey((k) => k + 1)} />}
          />
          <Route path="/assets" element={libraryPage(<AssetOverviewPage />)} />
          <Route path={BASE_LAYOUT_ROUTE} element={<BaseLayoutPage />} />
          <Route path={MAP_REGIONS_ROUTE} element={<MapRegionsPage />} />
          <Route path={SHOP_ITEMS_ROUTE} element={<ShopItemsPage />} />
          <Route path={HERO_PREVIEW_ROUTE} element={<HeroPreviewPage />} />
          <Route path={RANK_PREVIEW_ROUTE} element={<RankPreviewPage />} />
          <Route path={DEV_PREVIEW_ROUTE} element={<DevPreviewPage />} />
          <Route path={GROUP_PREVIEW_ROUTE} element={<GroupPreviewPage />} />
          <Route path={CHARACTER_REVIEW_ROUTE} element={<CharacterReviewPage />} />
          <Route path={GAME_CAPTURE_ROUTE} element={libraryPage(<GameCapturePage />)} />
          <Route path={EPISODE_PREVIEW_ROUTE} element={libraryPage(<EpisodePreviewPage books={books} />)} />
          <Route path={STORYBOARD_PREVIEW_ROUTE} element={libraryPage(<StoryboardPreviewPage />)} />
          <Route path={SCENE_PREVIEW_ROUTE} element={<SceneBoardPage />} />
          <Route
            path="/characters"
            element={libraryPage(<CharacterGrid tree={tree} onChange={() => setRefreshKey((k) => k + 1)} />)}
          />
          <Route
            path="/drama"
            element={<DramaPage onCapture={remember} books={books} booksReady={booksReady} tree={tree} onChange={() => setRefreshKey((k) => k + 1)} />}
          />
          <Route path={WORKFLOW_PATH} element={<WorkflowPage />} />
          <Route path={GLOBAL_SOURCE_PATH} element={<GlobalWorkflowSourcePage />} />
          <Route path={`${WORKFLOW_PATH}/category/:category`} element={<GlobalWorkflowCategoryPage />} />
          <Route path={`${WORKFLOW_PATH}/settings/:group`} element={<GlobalWorkflowGroupPage />} />
          <Route path={`${WORKFLOW_PATH}/:module`} element={<WorkflowPage />} />
          <Route path={`${WORKFLOW_PATH}/:module/:storySection`} element={<WorkflowPage />} />
          <Route path={FILMING_KNOWLEDGE_PATH} element={<FilmingKnowledgePage />} />
          <Route path={GLOSSARY_PATH} element={<GlossaryPage />} />
          <Route path={OVERVIEW_PATH} element={<WorkflowMapPage />} />
          <Route path={PROCESS_QC_REPO_PATH} element={<ProcessQcRepoPage />} />
          <Route path={REVIEW_STRATEGY_PATH} element={<ReviewStrategyPage />} />
          <Route path={REVIEW_RUN_ROUTE} element={<ReviewRunPage />} />
          <Route path={REVIEW_ITEM_ROUTE} element={<ReviewItemPage />} />
          <Route path={REVIEW_LAW_ROUTE} element={<ReviewLawPage />} />
          <Route path={REVIEW_ISSUES_ROUTE} element={<ReviewIssuesPage />} />
          <Route path={REVIEW_CORRECTIONS_ROUTE} element={<ReviewCorrectionsPage />} />
          <Route path={PROCESS_QC_DRAMA_ROUTE} element={<ProcessQcDramaPage />} />
          <Route path="/research" element={<ResearchPage />} />
          <Route
            path="/deleted"
            element={<DeletedView tree={tree} onChange={() => setRefreshKey((k) => k + 1)} />}
          />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes></Suspense>
      </main>
    </div></TreeLoaderContext.Provider></GlobalWorkflowProvider>
  );
}
