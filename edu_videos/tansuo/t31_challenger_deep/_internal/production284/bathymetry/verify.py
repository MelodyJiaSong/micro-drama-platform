from pathlib import Path
import hashlib
import json
import math
import numpy as np
from PIL import Image

here = Path(__file__).resolve().parent
episode = here.parents[2]
p = json.loads((here / 'prepared.json').read_text(encoding='utf-8'))
g = json.loads((here / p['grid_native']).read_text(encoding='utf-8'))
m = json.loads((here / p['mesh_grid']).read_text(encoding='utf-8'))
raw = episode / p['raw_path']
assert hashlib.sha256(raw.read_bytes()).hexdigest() == p['raw_sha256']
with Image.open(raw) as image:
    a = np.asarray(image)
    tags = image.tag_v2
    assert a.shape == (240, 360) and a.dtype == np.float32
    assert tags[33550] == (1 / 240, 1 / 240, 0)
    assert tags[33922] == (0, 0, 0, 141.5, 11.8, 0)
    keydir = tags[34735]
    geokeys = {keydir[i]: keydir[i + 3] for i in range(4, len(keydir), 4)}
    assert geokeys[2048] == 4326 and geokeys[1025] == 1
assert np.array_equal(np.asarray(g['elevation_m'], dtype=np.float32), a)
assert np.array_equal(np.asarray(m['elevation_m'], dtype=np.float32), a[::2, ::2])
assert np.isfinite(a).all() and (a < 0).all() and (a > -99999).all()
lon = np.asarray(g['lon'])
lat = np.asarray(g['lat'])
assert np.all(np.diff(lon) > 0) and np.all(np.diff(lat) < 0)
assert np.isclose(lon[0] - .5 / 240, 141.5) and np.isclose(lon[-1] + .5 / 240, 143)
assert np.isclose(lat[0] + .5 / 240, 11.8) and np.isclose(lat[-1] - .5 / 240, 10.8)
assert float(a.min()) == p['min_elevation_m'] and float(a.max()) == p['max_elevation_m']
for name in ['grid_native15s.json', 'grid_mesh30s.json']:
    assert hashlib.sha256((here / name).read_bytes()).hexdigest() == p[name + '_sha256']
center_lon, center_lat = 142.25, 11.3
radius_m = 6378137
metric = {'schema_version': 1, 'derivation': 'Local equirectangular approximation on WGS84 semi-major radius; coordinates in metres; suitable regional visualization, not precise geodesy. Z is unchanged EGM2008 elevation, vertical exaggeration 1.', 'origin_lonlat_degrees': [center_lon, center_lat], 'earth_radius_m': radius_m, 'x_east_m': ((np.asarray(m['lon']) - center_lon) * math.pi / 180 * radius_m * math.cos(math.radians(center_lat))).tolist(), 'y_north_m': ((np.asarray(m['lat']) - center_lat) * math.pi / 180 * radius_m).tolist(), 'elevation_m': m['elevation_m'], 'array_order': 'elevation_m[north_to_south][west_to_east]', 'source': p['mesh_grid']}
(here / 'grid_mesh_metric.json').write_text(json.dumps(metric, separators=(',', ':')), encoding='utf-8')
result = {'status': 'passed', 'checks': ['TIFF signature and F32 decode', 'SHA256', 'TIFF tiepoint, scale, EPSG4326 and PixelIsArea', 'all 86400 values finite, ocean negative, no nodata', 'JSON arrays exactly match TIFF values and subsampling', 'coordinate center vectors and bbox edge agreement', 'min/max recomputed from pixels'], 'native_output_step_arcseconds': 15, 'nominal_pixel_spacing_m_at_center': {'east': float(radius_m * math.pi / 180 / 240 * math.cos(math.radians(center_lat))), 'north': float(radius_m * math.pi / 180 / 240)}, 'metric_mesh': 'grid_mesh_metric.json', 'metric_mesh_sha256': hashlib.sha256((here / 'grid_mesh_metric.json').read_bytes()).hexdigest(), 'not_verified': ['No independent hydrographic survey comparison', 'No Source ID per pixel extraction', 'No assertion that ImageServer output reproduces all native NetCDF values', 'No new audio/video, no visual art or film approval']}
(here / 'verification.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
p.update(verification='verification.json', metric_mesh='grid_mesh_metric.json', data_interpretation_zh='文件名native15s仅表示按产品标称原生15角秒格距导出；已核实输出范围、单位和负高程，未与原始NetCDF逐值交叉核对。区域数据可用于三维地形示意，不能称全海深精测。')
(here / 'prepared.json').write_text(json.dumps(p, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, indent=2))
