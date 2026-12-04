"""Check analytical boundaries and attribution for the GeoAI Book adaptations."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/'book/notebooks'))
sys.path.insert(0, str(ROOT/'scripts'))
from geoai_book_examples import (search_recipe, catalog_fixture, select_items,
    difference_mask, binary_scores, similar_locations, embedding_fixture, export_result)
from build_geoai_book_lesson import build


class GeoAIBookExamples(unittest.TestCase):
    def test_metadata_filters_do_not_turn_unknown_cloud_into_clear(self):
        recipe = search_recipe()
        self.assertEqual([x['id'] for x in select_items(catalog_fixture(), recipe)],
                         ['invented-clear', 'invented-clear-later'])
        recipe['query']['eo:cloud_cover']['lt'] = 100
        recipe['limit'] = 10
        self.assertEqual(len(select_items(catalog_fixture(), recipe)), 3)
        recipe['bbox'] = [10, 20, 9, 21]
        with self.assertRaises(ValueError):
            select_items(catalog_fixture(), recipe)

    def test_invalid_pixels_are_excluded_from_threshold_and_denominators(self):
        before = np.zeros((2, 2))
        after = np.array([[0., 2.], [1000., np.nan]])
        diff, mask, keep, cutoff = difference_mask(before, after, [[1, 1], [0, 1]], 1)
        self.assertEqual(cutoff, 1)
        np.testing.assert_array_equal(mask, [[0, 1], [0, 0]])
        self.assertTrue(np.isnan(diff[1]).all())
        score = binary_scores(mask, [[0, 1], [1, 1]], keep)
        self.assertEqual(score, {'TP': 1, 'FP': 0, 'FN': 0, 'TN': 1, 'valid_pixels': 2, 'IoU': 1.0})
        self.assertIsNone(binary_scores(np.zeros((2,2)), np.zeros((2,2)), keep)['IoU'])
        with self.assertRaises(ValueError):
            difference_mask(before, after, np.zeros((2, 2)))
        with self.assertRaises(ValueError):
            difference_mask(before, after[:1], keep)

    def test_cosine_ranking_excludes_self_and_is_scale_invariant(self):
        values = [[1, 0], [2, 0], [0, 2], [-1, 0]]
        indices, scores = similar_locations(values, 0, 3)
        np.testing.assert_array_equal(indices, [1, 2, 3])
        np.testing.assert_allclose(scores, [1, 0, -1])
        for bad in ([[0, 0], [1, 2]], [[np.nan, 1], [2, 3]], [1, 2]):
            with self.assertRaises(ValueError):
                similar_locations(bad, 0, 1)

    def test_spatial_holdout_and_export_preserve_evidence(self):
        vectors, coords, labels, test = embedding_fixture()
        self.assertEqual((int(test.sum()), int((~test).sum())), (12, 36))
        self.assertLess(coords[~test, 0].max(), coords[test, 0].min())
        self.assertEqual(set(labels[~test]), {0, 1})
        self.assertEqual(vectors.shape, (48, 6))
        with tempfile.TemporaryDirectory() as directory:
            data, method = export_result(coords, labels, labels, test, directory, n_neighbors=3)
            features = json.loads(data.read_text())['features']
            self.assertEqual(len(features), 48)
            self.assertEqual(sum(f['properties']['split'] == 'test' for f in features), 12)
            self.assertTrue(all(f['properties']['synthetic'] for f in features))
            self.assertEqual(features[0]['geometry']['coordinates'], coords[0].tolist())
            self.assertEqual(json.loads(method.read_text())['adapted_code_license'], 'CC-BY-4.0')
            self.assertEqual(json.loads(method.read_text())['n_neighbors'], 3)

    def test_notebook_and_source_attribution_remain_current(self):
        build(check=True)
        assets = ROOT/'book/notebooks/assets/geoai-book'
        manifest = json.loads((assets/'provenance.json').read_text())
        self.assertEqual(manifest['author'], 'Qiusheng Wu')
        self.assertEqual(len(manifest['sources']), 3)
        for source in manifest['sources']:
            self.assertEqual(len(source['git_blob_sha']), 40)
            self.assertTrue(source['cells'])
        for name in ['README.md', 'DATA_SOURCES.md', 'book/references.md',
                     'book/advanced/geoai-book.md', 'book/geoai/primer.md']:
            text = (ROOT/name).read_text(encoding='utf-8')
            self.assertIn('book.opengeoai.org', text)
            self.assertIn('CC BY 4.0', text)
        nb = json.loads((ROOT/'book/notebooks/23_geoai_book_browser_examples.ipynb').read_text(encoding='utf-8'))
        codes = [''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code']
        self.assertEqual(len(codes), 8)
        self.assertIn('RUN_LIVE_STAC = False', codes[2])
        self.assertIn('vectors[~test_strip], reference_labels[~test_strip]', codes[6])


if __name__ == '__main__':
    unittest.main()
