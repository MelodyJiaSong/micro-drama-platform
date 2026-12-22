import json
from pathlib import Path


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


import hashlib
from PIL import Image, ImageOps


def offset(im, marks):
    # The skull edges and nose tip are reviewed pixel coordinates, never a gaze label.
    x0, x1, y = marks['head']
    nx, ny = marks['nose']
    other = marks['partner_x']
    w = x1 - x0
    cx = (x0 + x1) / 2
    if not (0 <= x0 < x1 < im.width and 5 <= y < ny < im.height - 4
            and w >= 60 and 3 <= nx < im.width - 3 and 0 <= other < im.width
            and abs(other - cx) >= w and abs(nx - cx) <= .65 * w):
        raise ValueError('无法分辨两人或面部')
    # On these frames check that the nose patch is skin and the head band is present.
    patch = im.crop((nx - 3, ny - 3, nx + 4, ny + 4)).resize((1, 1))
    r, g, b = patch.getpixel((0, 0))
    band = ImageOps.grayscale(im.crop((x0, y - 4, x1, y + 4))).resize((1, 1)).getpixel((0, 0))
    if not (r > g > b and r - b >= 22 and band < 95):
        raise ValueError('检查肤色采样、头部边界与光照')
    return (nx - cx) * (1 if other > cx else -1) / w


def compare(first, second):
    if first < .25:
        raise ValueError('起始侧脸不明确')
    if second >= .25:
        return True
    if abs(second) <= .08:
        return False
    raise ValueError('没有把握，不自动判定')


def check(folder):
    data = read(folder / 'input.json')
    values = []
    for name in ('reference', 'picture'):
        f = folder / (name + '.png')
        m = data[name]
        if hashlib.sha256(f.read_bytes()).hexdigest() != m['sha256']:
            raise ValueError('画面变化，需要重新定位')
        with Image.open(f) as im:
            if im.mode != 'RGB' or list(im.size) != m['size'] or im.n_frames != 1:
                raise ValueError('无效画面')
            values.append(offset(im, m))
    return compare(*values)


if __name__ == '__main__':
    root = Path(__file__).resolve().parent
    print(json.dumps({side: check(root / side) for side in ('before', 'after')}))
