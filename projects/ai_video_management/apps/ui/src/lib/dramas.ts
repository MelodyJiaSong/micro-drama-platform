import type { TreeNode } from "../types";

/** Every drama root in the tree — flat ones and series members alike. Walks by
 *  the backend's `is_drama` flag, never by path depth (a series member is three
 *  segments deep). */
export function collectDramaNodes(tree: TreeNode | null): TreeNode[] {
  if (!tree) return [];
  const out: TreeNode[] = [];
  const queue: TreeNode[] = [tree];
  while (queue.length > 0) {
    const node = queue.shift()!;
    if (node.is_drama === true && node.path?.startsWith("ai_videos/")) {
      out.push(node);
      continue; // a drama never nests another drama
    }
    for (const c of node.children ?? []) queue.push(c);
  }
  return out;
}
