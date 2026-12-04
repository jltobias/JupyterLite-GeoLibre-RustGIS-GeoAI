"""Verify the published lesson and execute its default code in real Pyodide."""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STEM = '23_geoai_book_browser_examples'


def main():
    from playwright.sync_api import sync_playwright
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--pyodide', action='store_true')
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    base = args.base_url.rstrip('/')
    with sync_playwright() as pw:
        browser = pw.chromium.launch()
        page = browser.new_page(viewport={'width': 1280, 'height': 960})
        for slug in ['advanced/geoai-book', 'notebooks/'+STEM]:
            for width in (1280, 390):
                page.set_viewport_size({'width': width, 'height': 960})
                response = page.goto(base+'/'+slug+'.html')
                assert response.ok
                assert page.locator('article').get_by_role('link', name='CC BY 4.0', exact=False).count()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (slug, width)
                assert page.locator('article img').count()
                if args.screenshots:
                    page.screenshot(path=str(args.screenshots/(slug.split('/')[-1]+f'-{width}.png')), full_page=True)
        print('GeoAI Book chapter and notebook: attribution and desktop/mobile layout passed', flush=True)
        if args.pyodide:
            config = ROOT/'site/lite/extensions/@jupyterlite/pyodide-kernel-extension/static/schema/kernel.v0.schema.json'
            url = json.loads(config.read_text())['properties']['pyodideUrl']['default']
            page.goto(base+'/intro.html')
            if url.endswith('.mjs'):
                page.evaluate('''async url => {const {loadPyodide}=await import(url);
                    window.runtime=await loadPyodide();}''', url)
            else:
                page.add_script_tag(url=url)
                page.evaluate('async () => {window.runtime=await loadPyodide();}')
            page.evaluate('''source => {
                runtime.FS.writeFile('/home/pyodide/geoai_book_examples.py',source);
                runtime.runPython("import os; os.environ['MPLBACKEND']='agg'");
            }''', (ROOT/'book/notebooks/geoai_book_examples.py').read_text(encoding='utf-8'))
            nb = json.loads((ROOT/'book/notebooks'/f'{STEM}.ipynb').read_text(encoding='utf-8'))
            codes = [''.join(c['source']) for c in nb['cells'] if c['cell_type']=='code']
            live_requests = []
            page.on('request', lambda request: live_requests.append(request.url)
                    if 'planetarycomputer.microsoft.com/api/stac' in request.url else None)
            for i, code in enumerate(codes, 1):
                page.evaluate('async code => {await runtime.runPythonAsync(code);}', code)
                print(f'Real Pyodide: GeoAI Book cell {i}/{len(codes)} passed', flush=True)
            assert not live_requests, live_requests
            result = page.evaluate('''async () => await runtime.runPythonAsync(`
assert sys.platform == 'emscripten'
assert live_result is None and RUN_LIVE_STAC is False
assert 'torch' not in sys.modules and 'geoai' not in sys.modules
assert len(items) == 2 and all(x['properties']['synthetic'] for x in items)
assert len(neighbors) == 5 and query_index not in neighbors
assert scores['valid_pixels'] == int(usable.sum())
assert not change_mask[~usable].any()
assert classifier.n_samples_fit_ == 36
assert test_strip.sum() == 12
assert json.loads(method_path.read_text())['synthetic'] is True
assert json.loads(method_path.read_text())['n_neighbors'] == classifier.n_neighbors
json.dumps({'predictions': prediction.tolist(), 'neighbors': neighbors.tolist(),
            'test_accuracy': float(test_accuracy), 'flagged': int(change_mask.sum())})
`)''')
            print('Browser result:', result, flush=True)
            # Controlled failure: a live service error must never return invented records.
            page.route('https://planetarycomputer.microsoft.com/api/stac/**',
                       lambda route: route.fulfill(status=503, body='Unavailable',
                           headers={'Access-Control-Allow-Origin': '*'}))
            page.evaluate('async code => {await runtime.runPythonAsync(code);}',
                          codes[2].replace('RUN_LIVE_STAC = False', 'RUN_LIVE_STAC = True'))
            assert page.evaluate('() => runtime.runPython("live_result is None")')
            assert live_requests
            print('Optional live request: controlled HTTP failure yields no fabricated result', flush=True)
        browser.close()


if __name__ == '__main__':
    main()
