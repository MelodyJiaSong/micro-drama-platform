import { fetchFile } from "../api";

// Source thumbnails embedded in development notes. This is not a navigation index.
interface SharedLibrary {
  assets: { id: string; name: string; image: { anchor: string; status: string } }[];
}

export async function loadSharedLibrary(root: string): Promise<SharedLibrary> {
  const file = await fetchFile(root + "/library.json");
  const data = JSON.parse(file.content) as SharedLibrary;
  if (!Array.isArray(data.assets) || data.assets.some(a => !a.id || !a.name || !a.image)) {
    throw new Error("公共资产目录格式不完整，请检查 library.json。");
  }
  return data;
}
