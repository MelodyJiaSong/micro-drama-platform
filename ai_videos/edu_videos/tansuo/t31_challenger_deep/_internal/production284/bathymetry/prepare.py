from pathlib import Path
import hashlib
import json
from datetime import datetime, timezone
import requests
import numpy as np
from PIL import Image
import sys

HERE = Path(__file__).resolve().parent
EPISODE = HERE.parents[2]
RAW = EPISODE / 'assets/references/bathymetry_v2'
RAW.mkdir(parents=True, exist_ok=True)
if (HERE / 'prepared.json').exists() and '--refresh' not in sys.argv:
    saved = json.loads((HERE / 'prepared.json').read_text(encoding='utf-8'))
    raw = EPISODE / saved['raw_path']
    assert hashlib.sha256(raw.read_bytes()).hexdigest() == saved['raw_sha256']
    print('Existing verified download retained. Use --refresh only for an intentional new request.')
    sys.exit(0)
BASE = 'https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/DEM_all/ImageServer'
DATASETS = 'https://www.ncei.noaa.gov/maps/grid-extract/js/app/datasets.json'
events = []


def get(url, params=None, name=None):
    event = {'at': datetime.now(timezone.utc).isoformat(), 'url': url, 'params': params, 'paid': False}
    events.append(event)
    (HERE / 'requests.json').write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding='utf-8')
    r = requests.get(url, params=params, timeout=50)
    event.update(status=r.status_code, actual_url=r.url, content_type=r.headers.get('Content-Type'), bytes=len(r.content), sha256=hashlib.sha256(r.content).hexdigest())
    if name:
        (HERE / name).write_bytes(r.content)
    (HERE / 'requests.json').write_text(json.dumps(events, ensure_ascii=False, indent=2), encoding='utf-8')
    r.raise_for_status()
    return r


datasets = get(DATASETS, name='official_grid_extract_datasets.json').json()
chosen = [d for d in datasets if d['name'] == 'ETOPO_2022 (Ice Surface; 15 arcseconds)'][0]
assert BASE in chosen['urlTemplate']
meta = get(BASE, {'f': 'pjson'}, 'imageserver.json').json()
assert 'error' not in meta
query = get(BASE + '/query', {'f': 'pjson', 'where': "Name='ETOPO_2022_v1_15s_surface_elev'", 'outFields': '*', 'returnGeometry': 'false'}, 'selected_raster.json').json()
assert 'error' not in query and len(query.get('features', [])) > 0, query
params = {'bbox': '141.5,10.8,143,11.8', 'bboxSR': 4326, 'imageSR': 4326, 'size': '360,240', 'format': 'tiff', 'pixelType': 'F32', 'interpolation': 'RSP_NearestNeighbor', 'compression': 'LZ77', 'renderingRule': json.dumps({'rasterFunction': 'none'}), 'mosaicRule': json.dumps({'where': "Name='ETOPO_2022_v1_15s_surface_elev'"}), 'f': 'pjson'}
export = get(BASE + '/exportImage', params, 'export_response.json').json()
assert 'error' not in export and 'href' in export, export
filename = 'etopo2022_challenger_native15s_360x240.tif'
r = get(export['href'])
assert r.content[:4] in [b'II*\x00', b'MM\x00*'], r.content[:100]
(RAW / filename).write_bytes(r.content)
with Image.open(RAW / filename) as image:
    values = np.asarray(image).copy()
    tags = {str(k): str(v) for k, v in image.tag_v2.items()}
assert values.shape == (240, 360) and values.dtype == np.float32, (values.shape, values.dtype)
assert np.isfinite(values).all() and np.all(values < 0) and np.all(values > -20000)
(HERE / 'geotiff_tags.json').write_text(json.dumps(tags, indent=2), encoding='utf-8')
extent = export['extent']
dx = (extent['xmax'] - extent['xmin']) / values.shape[1]
dy = (extent['ymax'] - extent['ymin']) / values.shape[0]
lon = extent['xmin'] + (np.arange(values.shape[1]) + .5) * dx
lat = extent['ymax'] - (np.arange(values.shape[0]) + .5) * dy
grid = {'schema_version': 1, 'source': 'NOAA NCEI ETOPO 2022 15 arc-second surface elevation', 'horizontal_crs': 'EPSG:4326', 'vertical_crs': 'EPSG:3855 EGM2008', 'x_axis': 'longitude_degrees_east', 'y_axis': 'latitude_degrees_north', 'z_axis': 'elevation_m_positive_up', 'array_order': 'elevation_m[row_north_to_south][column_west_to_east]', 'lon': lon.tolist(), 'lat': lat.tolist(), 'elevation_m': values.tolist()}
(HERE / 'grid_native15s.json').write_text(json.dumps(grid, separators=(',', ':'), ensure_ascii=False), encoding='utf-8')
mesh = {**grid, 'derivation': 'Every second native sample in both axes, no interpolation, indices row=0,2,...238 and column=0,2,...358; use the explicit coordinate vectors.', 'lon': lon[::2].tolist(), 'lat': lat[::2].tolist(), 'elevation_m': values[::2, ::2].tolist()}
(HERE / 'grid_mesh30s.json').write_text(json.dumps(mesh, separators=(',', ':'), ensure_ascii=False), encoding='utf-8')
lo = tuple(int(x) for x in np.unravel_index(np.argmin(values), values.shape))
hi = tuple(int(x) for x in np.unravel_index(np.argmax(values), values.shape))
prepared = {'schema_version': 1, 'worker_id': 'v2_bathymetry', 'stage': 'research', 'role': 'researcher', 'status': 'complete', 'as_of': datetime.now(timezone.utc).isoformat(), 'dataset': 'ETOPO 2022 v1 15 arc-second surface elevation', 'official_product_url': 'https://www.ncei.noaa.gov/products/etopo-global-relief-model', 'official_license_url': 'https://www.ngdc.noaa.gov/mgg/global/relief/ETOPO2022/docs/1.2%20ETOPO%202022%20User%20Guide.pdf', 'license': 'Official User Guide section 4 explicitly permits private, academic and commercial uses.', 'citation': 'NOAA National Centers for Environmental Information. 2022: ETOPO 2022 15 Arc-Second Global Relief Model. NOAA National Centers for Environmental Information. doi:10.25921/fd45-gt74. Accessed 2026-12-06.', 'source_endpoint': BASE, 'raw_path': str((RAW / filename).relative_to(EPISODE)).replace('\\', '/'), 'raw_bytes': len(r.content), 'raw_sha256': hashlib.sha256(r.content).hexdigest(), 'dimensions': {'rows': 240, 'columns': 360}, 'bbox_edges_lonlat': [extent['xmin'], extent['ymin'], extent['xmax'], extent['ymax']], 'pixel_size_degrees': [dx, dy], 'pixel_size_arcseconds': [dx * 3600, dy * 3600], 'horizontal_crs': 'EPSG:4326 WGS84', 'vertical_datum': 'EGM2008 geoid EPSG:3855; approximate mean sea level, not instantaneous water depth', 'units': 'longitude/latitude degrees; elevation metres positive upward; ocean values negative', 'min_elevation_m': float(values.min()), 'max_elevation_m': float(values.max()), 'min_cell': {'row': lo[0], 'column': lo[1], 'lon': float(lon[lo[1]]), 'lat': float(lat[lo[0]])}, 'max_cell': {'row': hi[0], 'column': hi[1], 'lon': float(lon[hi[1]]), 'lat': float(lat[hi[0]])}, 'valid_cells': int(values.size), 'nodata_cells': 0, 'grid_native': 'grid_native15s.json', 'mesh_grid': 'grid_mesh30s.json', 'mesh_dimensions': {'rows': 120, 'columns': 180}, 'vertical_exaggeration': 1, 'limitations_zh': ['这是官方综合栅格数据，不是本项目新做的多波束原始声呐测量；不可将本栅格派生点阵称为原始回波点云。', '15角秒格距约450米，只支撑区域地形；不能精确再现10935米极值或米级海床细节，极值字幕必须另用原始测深研究及误差。', '未提取Source ID逐像元网格，不能声称每个格点均由直接船载实测覆盖。', '原生网格最深样本与更高精度极深点不是同一测量尺度；禁止把网格改成10935米或根据AI概念图捏造地形。', '三维重建时经纬度须先换成水平米制坐标；使用经度差乘cos纬度、纬度差换距离，Z保持米；不得把度与米直接同尺度使用。', '颜色、光照和揭示过程是可视化设计；若夸大纵轴须明示倍数。'], 'failed_candidates': [{'url': 'https://gis.ngdc.noaa.gov/arcgis/rest/services/DEM_mosaics/ETOPO_2022/ImageServer?f=pjson', 'result': 'HTTP 200 but JSON error.code=404 Service not found'}, {'url': 'https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/15s/15s_surface_elev_netcdf/ETOPO_2022_v1_15s_N15E135_surface.nc.ascii?lat[0:1:2],lon[0:1:2]', 'result': 'HTTP 500 HTML Internal Server Error; no data accepted'}, {'url': 'https://www.ngdc.noaa.gov/thredds/dodsC/global/ETOPO2022/15s/15s_surface_elev_netcdf/ETOPO_2022_v1_15s_N15E135_surface.nc.das', 'result': 'HTTP 503 HTML Service Unavailable; no data accepted'}], 'paid_service_calls': 0, 'audio_or_video_generated': False}
for name in ['grid_native15s.json', 'grid_mesh30s.json']:
    p = HERE / name
    prepared[name + '_sha256'] = hashlib.sha256(p.read_bytes()).hexdigest()
(HERE / 'prepared.json').write_text(json.dumps(prepared, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(prepared, ensure_ascii=True, indent=2))
