/** DramaPage — the drama-level main page.
 *
 * Opened by clicking a drama node in the left nav (→ `/drama?drama={path}`),
 * which also toggles the nav dropdown. It is the home of the drama-wide
 * actions that do not belong to one file:
 *  - 📥 导入: move recent Downloads into the drama — a shot render by its full
 *    `ep{N}_s{N}_st{N}` key into `renders/<条>/`, an asset view by its
 *    `bg` / `p` / `e` / `c` key — then the folder-name rename pass.
 *  - 资产库: the registered packages and spaces shared with the sidebar.
 * A drama with a module selected
 * shows its episode workflow below the actions; the actions stay reachable
 * there because downloaded takes only reach the shot pages through 导入.
 * A drama marked obsolete (`OBSOLETE.md` on it or its series) shows the
 * 「已过时」badge. (The old production console — takes, concat, subtitles,
 * production export, per-episode masters — went with follow-up 233.) */
import DramaReview from "./DramaReview";
import { registryHref, type AssetCatalog, type Continuity } from "../lib/continuity";
import type { Capture } from "../lib/gameCapture";
import { lazy, Suspense, useCallback, useMemo, useState } from "react";
import { useNavigate, useSearchParams } from "react-router-dom";
import { importFromDownloads } from "../api";
import { ApiError, type TreeNode } from "../types";
import { announceToast } from "../lib/announce";
import { ObsoleteBadge } from "./ObsoleteBadge";
import { BASE_LAYOUT_ROUTE } from "../lib/baseLayout";
import { processQcDramaUrl } from "../lib/processQc";
import { reviewRunHref } from "../lib/reviewRun";
import { MAP_REGIONS_ROUTE } from "../lib/mapRegions";
import { GAME_CAPTURE_ROUTE } from "../lib/gameCapture";

const ProductionCards = lazy(() => import("./ProductionCards").then(m => ({default: m.ProductionCards})));
const EpisodeWorkflowPage = lazy(() => import("./EpisodeWorkflowPage").then(m => ({default: m.EpisodeWorkflowPage})));
const Fidelity = lazy(() => import("./Fidelity"));
const GameMusic = lazy(() => import("./GameMusic"));

export interface DramaPageProps {
  books?: Record<string, Continuity>;
  catalog?: AssetCatalog;
  booksReady?: boolean;
  onCapture?: (drama: string, data: Capture) => void;
  tree: TreeNode | null;
  onChange: () => void;
}

function findNodeByPath(tree: TreeNode | null, path: string): TreeNode | null {
  if (!tree) return null;
  const queue: TreeNode[] = [tree];
  while (queue.length > 0) {
    const node = queue.shift()!;
    if (node.path === path) return node;
    for (const c of node.children ?? []) queue.push(c);
  }
  return null;
}

export function DramaPage({ tree, onChange, books, catalog, booksReady, onCapture }: DramaPageProps): JSX.Element {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const dramaPath = searchParams.get("drama") ?? "";
  const [importBusy, setImportBusy] = useState<boolean>(false);
  // Bumped after an import so the episode workflow reloads and lists the new takes.
  const [imports, setImports] = useState<number>(0);

  const dramaNode = useMemo(() => findNodeByPath(tree, dramaPath), [tree, dramaPath]);
  const obsolete = dramaNode?.obsolete === true;

  const onImportClick = useCallback(async () => {
    if (importBusy) return;
    if (obsolete && !window.confirm("本剧已过时（见 OBSOLETE.md）。仍要把 Downloads 里匹配的文件导入到这部旧剧吗？")) return;
    setImportBusy(true);
    try {
      const result = await importFromDownloads(dramaPath);
      const errorCount = result.errors.length + result.rename.errors.length;
      announceToast(
        `已导入 ${result.moved.length} / 未导入 ${result.unmatched.length} ` +
          `/ 已重命名 ${result.rename.renamed.length} / 失败 ${errorCount}`,
      );
      setImports((n) => n + 1);
      onChange();
    } catch (err) {
      const kind = err instanceof ApiError ? (err.detail?.kind ?? `HTTP ${err.status}`) : String(err);
      announceToast(`导入失败: ${kind}`);
    } finally {
      setImportBusy(false);
    }
  }, [dramaPath, importBusy, obsolete, onChange]);

  const book = books?.[dramaPath];
  const deck = searchParams.get("deck");
  const boardHome = !deck && !searchParams.has("module") && !searchParams.has("manage");
  // The index verifies the capture marker. The board does not need the full
  // episode/shot tree, which can still be loading from disk.
  const earlyBoard = dramaNode?.branch && dramaNode.review_hint && !obsolete && book && (boardHome || deck === "board");
  if (!tree || (dramaNode?.branch && !earlyBoard)) return <div className="drama-page" role="status">加载剧集…</div>;

  if (!dramaPath || !dramaNode) {
    return (
      <div className="drama-page">
        <div className="drama-page-header">
          <h1>剧集主页</h1>
        </div>
        <div className="drama-page-empty">没有找到该剧集。请从左侧选择一部剧。</div>
      </div>
    );
  }

  const title = dramaNode.display_name || dramaNode.name;
  // Both music views fetch their own catalog and can open without continuity data.
  if (deck === "music" && (dramaNode.is_drama || book)) return <Suspense fallback={<p>正在加载曲库…</p>}>
    <GameMusic key={dramaPath} drama={dramaPath} />
  </Suspense>;
  if (deck === "library" || (deck && searchParams.has("instance"))) {
    if (!catalog) return <p role="status">正在读取资产登记…</p>;
    return <ProductionCards drama={dramaPath} catalog={catalog} book={book} onChange={onChange} />;
  }
  if (earlyBoard || deck || (boardHome && dramaNode.children?.some(n => n.name === "game_capture"))) {
    if (!booksReady && !earlyBoard) return <p role="status">正在加载本剧资产…</p>;
    if (book && (deck === "board" || deck === "game" || !deck)) {
      return <Suspense fallback={<p role="status">正在加载审阅资料…</p>}>
        <DramaReview key={dramaPath} drama={dramaPath} book={book} game={deck === "game"} onCapture={onCapture} />
      </Suspense>;
    }
    if (book && deck === "fidelity") {
      const entry = book.fidelity?.find(r => r.id === searchParams.get("audit"));
      if (!entry) return <p role="alert">本剧未登记这份原作对照。</p>;
      return <Suspense fallback={<p>正在加载原作对照…</p>}><Fidelity key={entry.digest} drama={dramaPath} entry={entry} /></Suspense>;
    }
    if (book) return <ProductionCards drama={dramaPath} catalog={catalog} book={book} onChange={onChange} />;
    if (deck) return <p role="alert">未找到可用的连续性资料。请从左栏重新选择。</p>;
  }
  const actions = (
    <div className="drama-page-actions" role="group" aria-label="资源管理">
      <button
        type="button"
        className="drama-page-action-btn"
        onClick={onImportClick}
        disabled={importBusy}
        title="从 Downloads 导入近 7 天的图片 / 视频：镜头条按完整 key（ep1_s1_st1）归位到该镜头的 renders/<条>/，资产图按 bg / p / e / c 键归位；随后按文件夹名整理资产图文件名。匹配不上的文件留在 Downloads。"
      >
        {importBusy ? "⏳ 导入中…" : "📥 导入"}
      </button>
      <button type="button" className="drama-page-action-btn"
        onClick={() => navigate(registryHref(dramaPath))}>资产库</button>
      <button
        type="button"
        className="drama-page-action-btn"
        onClick={() => navigate(processQcDramaUrl(dramaPath))}
        title="本剧的流程与自检（剧级）：本剧检查与继承自仓库级的检查分开看，缺陷与逃逸分析、出片检查结论、日志健康"
      >
        🔍 流程与自检
      </button>
      <button
        type="button"
        className="drama-page-action-btn"
        onClick={() => navigate(reviewRunHref(dramaPath))}
        title="本剧所有审查单（reviews/）：每次出片前出审查单，独立审稿人逐个打勾，最多 3 轮，用户确认后才出片"
      >
        ☑ 审查单
      </button>
      {obsolete && dramaNode.obsolete_note ? (
        <button
          type="button"
          className="drama-page-link-btn"
          onClick={() => navigate(`/file/${encodeURIComponent(dramaNode.obsolete_note!)}`)}
          title="打开 OBSOLETE.md：为什么过时、之后怎么处理"
        >
          📄 过时说明
        </button>
      ) : null}
      {dramaNode.children?.filter(child => [GAME_CAPTURE_ROUTE, BASE_LAYOUT_ROUTE, MAP_REGIONS_ROUTE].some(route =>
        !(book && route === GAME_CAPTURE_ROUTE) && child.navigation_href?.startsWith(`${route}?`))).map(child => (
        <button type="button" className="drama-page-action-btn" key={child.path} onClick={() => navigate(child.navigation_href!)}>
          {child.navigation_href?.startsWith(GAME_CAPTURE_ROUTE) ? "🎮" : "🗺"} {child.display_name || child.name}
        </button>
      ))}
    </div>
  );

  if (dramaNode.workflow && searchParams.get("module")) {
    return (
      <div className="drama-page-workflow">
        <div className="drama-page-toolbar">
          {obsolete ? <ObsoleteBadge note={dramaNode.obsolete_note} /> : null}
          {actions}
        </div>
        <Suspense fallback={<p role="status">正在读取本集…</p>}>
          <EpisodeWorkflowPage key={`${dramaPath}#${imports}`} dramaPath={dramaPath} title={title} reviewEpisode={book?.episode} />
        </Suspense>
      </div>
    );
  }

  return (
    <div className="drama-page">
      <div className="drama-page-header">
        <h1>{title}</h1>
        {obsolete ? <ObsoleteBadge note={dramaNode.obsolete_note} /> : null}
        <button
          type="button"
          className="drama-page-link-btn"
          onClick={() => navigate(`/file/${encodeURIComponent(`${dramaPath}/README.md`)}`)}
          title="打开本剧 README.md"
        >
          📖 打开 README
        </button>
      </div>
      {obsolete ? (
        <p className="drama-page-obsolete-note" role="note">
          本剧由已删除的旧流程制作或只服务旧流程，内容原样保留、只作参考；等用新流程重做时再更新。
        </p>
      ) : null}
      <section className="drama-page-section" aria-label="资源管理">
        <h2 className="drama-page-section-title">资源管理</h2>
        {actions}
      </section>
      {dramaNode.workflow_problem && <p role="alert">{dramaNode.workflow_problem}</p>}
      {dramaNode.workflow ? (
        <p className="drama-page-hint">从左侧展开 stage，选择要查看的集与模块。</p>
      ) : null}
    </div>
  );
}
