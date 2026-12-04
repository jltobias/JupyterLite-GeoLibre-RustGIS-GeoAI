"""Small browser adaptations of code in Qiusheng Wu's GeoAI with Python (2026).

Source: https://book.opengeoai.org/ and giswqs/GeoAI-Book revision
245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0. Adapted code: CC BY 4.0.
See assets/geoai-book/ATTRIBUTION.md for source cells and changes.
Inputs are invented teaching fixtures. No satellite model or external data runs.
Dependencies: NumPy; classifier cell additionally uses scikit-learn.
"""
from datetime import datetime
from pathlib import Path
import json
import numpy as np

BOOK = 'https://book.opengeoai.org/'
REVISION = '245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0'


def search_recipe():
    """Adapted from Downloading Remote Sensing Data, code cell 6 (zero-based)."""
    return {'collections': ['sentinel-2-l2a'],
            'bbox': [-83.95, 35.94, -83.91, 35.98],
            'datetime': '2025-06-01T00:00:00Z/2025-08-31T23:59:59Z',
            'query': {'eo:cloud_cover': {'lt': 10}}, 'limit': 3}


def catalog_fixture():
    """Invented metadata, not a cached response or downloadable image inventory."""
    records = [
        ('clear', [-83.96, 35.93, -83.90, 35.99], '2025-07-01T12:00:00Z', 4),
        ('cloudy', [-83.96, 35.93, -83.90, 35.99], '2025-07-03T12:00:00Z', 65),
        ('outside', [-84.20, 35.93, -84.10, 35.99], '2025-07-01T12:00:00Z', 2),
        ('old', [-83.96, 35.93, -83.90, 35.99], '2024-07-01T12:00:00Z', 3),
        ('unknown-cloud', [-83.96, 35.93, -83.90, 35.99], '2025-07-01T12:00:00Z', None),
        ('clear-later', [-83.96, 35.93, -83.90, 35.99], '2025-08-01T12:00:00Z', 8),
    ]
    return [{'id': 'invented-'+name, 'collection': 'sentinel-2-l2a', 'bbox': bbox,
             'properties': {'datetime': date, 'eo:cloud_cover': cloud, 'synthetic': True},
             'assets': {}} for name, bbox, date, cloud in records]


def select_items(items, recipe):
    """Local teaching filter; bbox overlap is not clipping or STAC server execution."""
    west, south, east, north = recipe['bbox']
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        raise ValueError('Use a non-antimeridian [west, south, east, north] bbox')
    start, end = [datetime.fromisoformat(x.replace('Z', '+00:00'))
                  for x in recipe['datetime'].split('/')]
    if start > end or recipe['limit'] < 1:
        raise ValueError('Invalid date interval or result limit')
    selected = []
    for item in items:
        left, bottom, right, top = item['bbox']
        props = item['properties']
        cloud = props.get('eo:cloud_cover')
        date = datetime.fromisoformat(props['datetime'].replace('Z', '+00:00'))
        overlaps = right >= west and left <= east and top >= south and bottom <= north
        if (item['collection'] in recipe['collections'] and overlaps and start <= date <= end
                and cloud is not None and np.isfinite(cloud)
                and cloud < recipe['query']['eo:cloud_cover']['lt']):
            selected.append(item)
    return selected[:recipe['limit']]


def image_fixture(seed=42):
    """Two invented, aligned NIR-like grids with a known edit and invalid cloud strip."""
    rng = np.random.default_rng(seed)
    row, col = np.mgrid[:32, :32]
    before = 0.25 + col * 0.003 + rng.normal(0, 0.005, row.shape)
    truth = (row >= 10) & (row < 22) & (col >= 14) & (col < 25)
    after = before + rng.normal(0, 0.008, row.shape) + truth * 0.11
    valid = ~((row < 5) & (col > 20))
    after[~valid] = np.nan
    return before, after, truth, valid


def difference_mask(before, after, valid, multiplier=2):
    """Adapted NIR difference/std threshold; adds shape, no-data and validity checks."""
    before, after = np.asarray(before, float), np.asarray(after, float)
    valid = np.asarray(valid, bool)
    if before.ndim != 2 or before.shape != after.shape or before.shape != valid.shape:
        raise ValueError('Before, after and validity mask must be aligned 2D arrays')
    if not np.isfinite(multiplier) or multiplier <= 0:
        raise ValueError('Threshold multiplier must be positive and finite')
    usable = valid & np.isfinite(before) & np.isfinite(after)
    if not usable.any():
        raise ValueError('No valid paired pixels')
    diff = np.full(before.shape, np.nan)
    diff[usable] = after[usable] - before[usable]
    threshold = multiplier * np.std(diff[usable])
    changed = usable & (np.abs(diff) > threshold)
    return diff, changed, usable, float(threshold)


def binary_scores(prediction, truth, valid):
    prediction, truth, valid = (np.asarray(x, bool) for x in (prediction, truth, valid))
    if prediction.shape != truth.shape or prediction.shape != valid.shape or not valid.any():
        raise ValueError('Matching arrays and at least one valid pixel are required')
    tp = int((prediction & truth & valid).sum())
    fp = int((prediction & ~truth & valid).sum())
    fn = int((~prediction & truth & valid).sum())
    tn = int((~prediction & ~truth & valid).sum())
    return {'TP': tp, 'FP': fp, 'FN': fn, 'TN': tn, 'valid_pixels': int(valid.sum()),
            'IoU': tp / (tp + fp + fn) if tp + fp + fn else None}


def embedding_fixture(seed=42):
    """Invented 6D representations at 48 invented sites, not Clay/AlphaEarth output."""
    rng = np.random.default_rng(seed)
    row, col = np.mgrid[:6, :8]
    labels = ((row + col) % 2).ravel()
    centers = np.array([[1, 0.2, 0.3, 0.8, 0.1, 0.4], [0.1, 0.9, 0.8, 0.2, 0.7, 0.3]])
    vectors = centers[labels] + rng.normal(0, 0.30, (48, 6))
    coords = np.column_stack((-83.95 + col.ravel() * 0.005, 35.94 + row.ravel() * 0.006))
    test = col.ravel() >= 6  # a held-out spatial strip, never used to fit
    return vectors, coords, labels, test


def similar_locations(vectors, query_index=0, top_k=5):
    """NumPy replacement for the book's geoai.embedding_similarity(cosine) call."""
    vectors = np.asarray(vectors, float)
    if vectors.ndim != 2 or len(vectors) < 2 or not np.isfinite(vectors).all():
        raise ValueError('Need at least two finite vectors in a 2D array')
    if not 0 <= query_index < len(vectors) or not 1 <= top_k < len(vectors):
        raise ValueError('Query index or top_k out of range')
    norms = np.linalg.norm(vectors, axis=1)
    if np.any(norms == 0):
        raise ValueError('Cosine similarity is undefined for a zero vector')
    normalized = vectors / norms[:, None]
    scores = np.clip(normalized @ normalized[query_index], -1, 1)
    eligible = np.arange(len(vectors)) != query_index
    indices = np.flatnonzero(eligible)[np.argsort(-scores[eligible], kind='stable')[:top_k]]
    return indices, scores[indices]


def export_result(coords, labels, prediction, test, folder='exports', n_neighbors=5):
    """Export the invented classifier result for GeoLibre or RustGIS inspection."""
    coords = np.asarray(coords, float)
    labels, prediction, test = np.asarray(labels), np.asarray(prediction), np.asarray(test, bool)
    if coords.shape != (len(labels), 2) or prediction.shape != labels.shape or test.shape != labels.shape:
        raise ValueError('Coordinates, labels, predictions and split must align')
    if not np.isfinite(coords).all() or np.any(np.abs(coords) > [180, 90]):
        raise ValueError('Invalid longitude/latitude coordinates')
    if not isinstance(n_neighbors, int) or n_neighbors < 1:
        raise ValueError('Record the positive integer neighbor count used by the classifier')
    features = [{'type': 'Feature', 'id': f'invented-{i:02d}',
                 'geometry': {'type': 'Point', 'coordinates': point.tolist()},
                 'properties': {'synthetic': True, 'reference_class': int(labels[i]),
                                'predicted_class': int(prediction[i]),
                                'split': 'test' if test[i] else 'train'}}
                for i, point in enumerate(coords)]
    collection = {'type': 'FeatureCollection', 'features': features}
    method = {'synthetic': True, 'book': BOOK, 'source_revision': REVISION,
              'method': f'KNeighborsClassifier(n_neighbors={n_neighbors}); invented representations',
              'n_neighbors': n_neighbors,
              'split': 'eastern two columns held out; no model selection on this test strip',
              'limits': 'No satellite foundation model, real imagery or disease observations. Teaching performance is not evidence of geographic transfer.',
              'adapted_code_license': 'CC-BY-4.0', 'attribution': 'Qiusheng Wu, GeoAI with Python (2026)'}
    directory = Path(folder)
    directory.mkdir(parents=True, exist_ok=True)
    data_path, method_path = directory/'geoai-book-invented.geojson', directory/'geoai-book-method.json'
    for path, content in [(data_path, collection), (method_path, method)]:
        path.write_text(json.dumps(content, indent=2, allow_nan=False)+'\n', encoding='utf-8')
    return data_path, method_path
