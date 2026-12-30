/**
 * Lazy sidebar tree (follow-up 280).
 *
 * The index lists names. Project branches carry navigation metadata, and
 * real folders load one level at a time, keyed by physical path. The tree
 * the app renders is always `applyLoaded(base, cache)`, so refetching the base or
 * one folder never loses what else was opened.
 */
import type { TreeNode } from "../types";

export interface LoadedDir {
  branch?: TreeNode;
  children: TreeNode[];
  /** Folder levels the fetch expanded (0 = everything below). */
  depth: number;
}

export type LoadedDirs = ReadonlyMap<string, LoadedDir>;

const isUnder = (path: string, dir: string): boolean => path.startsWith(`${dir}/`);

/** Fill every lazy stub whose folder has been loaded with that folder's
 * contents. A real folder can appear in more than one place (a shot folder sits
 * under both 影视改编 and Prompt 编译), so every occurrence is filled. A folder
 * the first load already listed is left as the server built it — a drama root's
 * children are navigation, not its raw listing — unless it was loaded in full
 * (`depth` 0, the recycle bin). Filling is recursive, so a stub inside a filled
 * folder takes its own load. */
export function applyLoaded(base: TreeNode, loaded: LoadedDirs): TreeNode {
  if (loaded.size === 0) return base;
  const fill = (node: TreeNode): TreeNode => {
    const entry = node.type === "directory" || node.type === "series" ? loaded.get(node.lazy_path ?? node.path) : undefined;
    if (node.branch && entry?.branch) {
      const branch = entry.branch;
      return { ...branch, children: branch.children?.map(fill) };
    }
    const hit = entry && (node.lazy || entry.depth === 0) ? entry : undefined;
    // A physical _internal stub can also carry projected files from its parent.
    const loadedPaths = new Set(hit?.children.map(child => child.path));
    const projected = node.lazy ? (node.children ?? []).filter(child => !loadedPaths.has(child.path)) : [];
    const children = hit ? [...hit.children, ...projected] : node.children;
    if (!children) return node;
    const next = children.map(fill);
    if (!hit && next.every((child, i) => child === children[i])) return node;
    const out: TreeNode = { ...node, children: next };
    if (hit) delete out.lazy;
    return out;
  };
  return fill(base);
}

/** The index includes series members for the drama picker. A member can be
 * requested immediately, before its parent series has returned. */
export function branchPaths(tree: TreeNode | null): Set<string> {
  const paths = new Set<string>();
  const walk = (node: TreeNode) => {
    if (node.branch) paths.add(node.path);
    if (!node.is_drama) node.children?.forEach(walk);
  };
  if (tree) walk(tree);
  return paths;
}

/** Lazy folders in `tree` that lie on the way to `path` (outermost first). */
export function lazyAncestors(tree: TreeNode | null, path: string): string[] {
  if (!tree) return [];
  const found = new Set<string>();
  const walk = (node: TreeNode): void => {
    const dir = node.lazy_path ?? node.path;
    if (node.lazy && dir && isUnder(path, dir)) found.add(dir);
    for (const child of node.children ?? []) walk(child);
  };
  walk(tree);
  return [...found].sort((a, b) => a.length - b.length);
}

/** Every still-lazy folder path (links into them cannot be checked yet). */
export function lazyDirs(tree: TreeNode | null): string[] {
  const out: string[] = [];
  const walk = (node: TreeNode): void => {
    if (node.lazy && node.path) out.push(node.lazy_path ?? node.path);
    for (const child of node.children ?? []) walk(child);
  };
  if (tree) walk(tree);
  return [...new Set(out)];
}

/** What a batch of changed files makes stale: the base tree when a change lands
 * outside every lazy stub of it (navigation, decision records, new takes in a
 * listed folder…), and each loaded folder that contains a changed path. */
export function staleAfter(base: TreeNode | null, loaded: LoadedDirs, changed: readonly string[]):
  { base: boolean; dirs: string[] } {
  const stubs = lazyDirs(base);
  const baseStale = changed.some(p => p === "*" || !stubs.some(dir => isUnder(p, dir))
    || stubs.some(dir => p === dir + "/README.md" || p === dir + "/OBSOLETE.md" || p === dir + "/series.json"));
  const dirs = [...loaded.keys()].filter(dir => {
    const branch = loaded.get(dir)?.branch;
    // A change below a shot or asset folder cannot affect the project navigation.
    const nested = branch ? lazyDirs(branch) : [];
    return changed.some(p => {
      if (p === "*") return true;
      if (!isUnder(p, dir)) return false;
      // The workflow branch contains a registry link, never a listing of
      // intermediate asset files. Independently opened folders still refresh.
      if (branch?.is_drama && isUnder(p, dir + "/2_世界观人设")) return false;
      return !nested.some(child => isUnder(p, child));
    });
  });
  return { base: baseStale, dirs };
}

/** `isKnown` for link checking: a path is known when the loaded tree lists it,
 * or when it lies inside a folder that has not been loaded yet. */
export function knownPredicate(knownPaths: readonly string[], unloaded: readonly string[]): (path: string) => boolean {
  const known = new Set(knownPaths);
  return (path: string) => known.has(path) || unloaded.some(dir => isUnder(path, dir));
}
