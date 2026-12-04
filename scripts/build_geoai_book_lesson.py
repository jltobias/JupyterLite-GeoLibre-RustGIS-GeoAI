"""Build attributed browser adaptations from Qiusheng Wu's GeoAI with Python.

Adapted lesson code: CC BY 4.0; see notebooks/assets/geoai-book/ATTRIBUTION.md.
"""
import argparse
import json
import textwrap
from build_learning_media import NOTEBOOKS, transform, write_or_check

STEM = '23_geoai_book_browser_examples'
AUTHORED = [
('markdown', '''# 23 — GeoAI with Python: small browser examples

**Question:** what changes when we move from finding imagery, to applying a rule, to learning a classifier?

These are **adaptations of code by Qiusheng Wu** in *GeoAI with Python: A Practical Guide to Open-Source Geospatial AI* (2026), [book.opengeoai.org](https://book.opengeoai.org/). Adapted code is credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Read the [companion chapter](https://jltobias.github.io/JupyterLite-GeoLibre-RustGIS-GeoAI/advanced/geoai-book.html) and the bundled [attribution and changes](assets/geoai-book/ATTRIBUTION.md).

The default run uses **invented catalog records, invented pixels and invented six-number feature vectors**. It does not download satellite imagery or run a foundation model. It does run real array operations, cosine retrieval and a scikit-learn classifier. Package loading needs internet on first use; the default data are created locally. Run every cell in order with **Shift+Enter**.'''),
('code', '''
import sys
if sys.platform == "emscripten":
    from pyodide_js import loadPackage
    await loadPackage(["numpy", "pandas", "matplotlib", "scikit-learn", "ipython"])
import json
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from IPython.display import display, FileLink
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import accuracy_score, confusion_matrix
from geoai_book_examples import (search_recipe, catalog_fixture, select_items,
    image_fixture, difference_mask, binary_scores, embedding_fixture,
    similar_locations, export_result)
print("Ready: local teaching data; no pretrained satellite model loaded.")
'''),
('markdown', '''## 1. Discover imagery before analyzing it

**Source:** Wu, [Downloading Remote Sensing Data](https://book.opengeoai.org/book/data/download-data/), “Searching for Items” and “Inspecting Items and Assets.” We retain the Knoxville search area, Sentinel-2 collection, summer 2025 dates and cloud-cover filter. We replace `pystac_client` with a transparent dictionary and a local teaching filter. **These returned records are invented, not Microsoft Planetary Computer search results.**

The bounding box is `[west, south, east, north]`, in longitude/latitude degrees. Intersecting it identifies candidate acquisitions; it does not clip their pixels. Cloud cover describes a scene, not necessarily conditions inside your study area. Unknown cloud cover is excluded instead of treated as zero.'''),
('code', '''
recipe = search_recipe()
items = select_items(catalog_fixture(), recipe)
display(pd.DataFrame([{"id": item["id"],
                       "date": item["properties"]["datetime"],
                       "scene_cloud_percent": item["properties"]["eo:cloud_cover"],
                       "asset_count": len(item["assets"])} for item in items]))
print("INVENTED catalog exercise:", len(items), "selected records; no imagery assets.")
print(json.dumps(recipe, indent=2))
'''),
('markdown', '''### Optional live metadata request

The next cell is off by default. Set `RUN_LIVE_STAC = True` to send the displayed public search parameters to Microsoft Planetary Computer. Browser `pyfetch` uses an asynchronous request; it still needs network access and service CORS permission. A failure is reported explicitly and never replaced with invented results. `limit` bounds this one page; we do not follow pagination. This query is **data discovery, not AI inference**, and it does not download or sign image assets.

For the author's complete download workflow, open the [original notebook in Colab](https://colab.research.google.com/github/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/data/download-data.ipynb). Review the upstream setup and dataset terms first.'''),
('code', '''
RUN_LIVE_STAC = False
live_result = None
if RUN_LIVE_STAC:
    from urllib.parse import urlencode
    params = {"collections": ",".join(recipe["collections"]),
              "bbox": ",".join(map(str, recipe["bbox"])),
              "datetime": recipe["datetime"], "query": json.dumps(recipe["query"]),
              "limit": recipe["limit"]}
    url = "https://planetarycomputer.microsoft.com/api/stac/v1/search?" + urlencode(params)
    try:
        if sys.platform == "emscripten":
            import asyncio
            from pyodide.http import pyfetch
            async def fetch_live_metadata():
                response = await pyfetch(url)
                if not response.ok:
                    raise RuntimeError(f"STAC HTTP {response.status}")
                return await response.json()
            live_result = await asyncio.wait_for(fetch_live_metadata(), timeout=30)
        else:
            from urllib.request import urlopen
            with urlopen(url, timeout=30) as response:
                live_result = json.load(response)
        features = live_result["features"]
        print("LIVE metadata records:", len(features))
        for feature in features:
            print(feature["id"], list(feature.get("assets", {})))
    except Exception as error:
        live_result = None
        print(f"Live request failed ({type(error).__name__}): {error}")
        print("No live result is available. The earlier invented exercise remains separate.")
else:
    print("Live STAC request is off. No remote data request was made.")
'''),
('markdown', '''## 2. A change rule you can inspect

**Source:** Wu, [Change Detection](https://book.opengeoai.org/book/core-tasks/change-detection/), “Image Differencing.” The book's example subtracts two NIR arrays and flags absolute differences above twice their standard deviation. Here we replace Landsat files with two aligned **32 × 32 invented arrays**, add a known invalid strip, and compute the threshold only over valid paired pixels.

`after - before` means “what changed at this cell?” It does not tell us why. The threshold is a chosen statistical rule, **not a trained AI model**. “Flagged” does not mean statistically significant, flooded or diseased. The arrays have no actual sensor units, georeferencing or observed dates. Real use requires co-registration, comparable bands/scaling, cloud handling and independent validation.'''),
('code', '''
before, after, truth, valid = image_fixture()
diff, change_mask, usable, threshold = difference_mask(before, after, valid, multiplier=2)
scores = binary_scores(change_mask, truth, usable)
print("INVENTED pixels; threshold:", round(threshold, 4))
print("Flagged / valid pixels:", int(change_mask.sum()), "/", int(usable.sum()))
print("Known-fixture checks:", scores)
fig, axes = plt.subplots(1, 4, figsize=(14, 3.5), layout="constrained")
shared_min = min(float(np.nanmin(before)), float(np.nanmin(after)))
shared_max = max(float(np.nanmax(before)), float(np.nanmax(after)))
diff_limit = float(np.nanmax(np.abs(diff))) or 1.0
for ax, data, title, cmap in zip(axes,
        [before, after, diff, np.where(usable, change_mask.astype(float), np.nan)],
        ["Invented before", "Invented after", "Paired difference", "Rule flags (not AI)"],
        ["viridis", "viridis", "RdBu_r", "Reds"]):
    artist = ax.imshow(data, cmap=cmap)
    if ax in axes[:2]:
        artist.set_clim(shared_min, shared_max)
    elif ax is axes[2]:
        artist.set_clim(-diff_limit, diff_limit)
    else:
        artist.set_clim(0, 1)
    ax.set_title(title)
    ax.set_xlabel("Column")
    ax.set_ylabel("Row")
    fig.colorbar(artist, ax=ax, shrink=0.6)
plt.show()
'''),
('markdown', '''### Change an assumption, not the story

Try two threshold multipliers. The printed Intersection over Union (IoU) compares flags with the **known edit inserted by our fixture generator**. It is intersection divided by union; an empty union is reported as undefined. Excluded cloud/no-data cells are absent from every denominator. This test checks our teaching example, not a model's accuracy on Earth imagery.

Wu's same chapter also provides ChangeStar neural-model inference. That is a different computation requiring full Python and model weights. [Open the original change-detection notebook](https://colab.research.google.com/github/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/core_tasks/change-detection.ipynb) to pursue it; this lesson does not run ChangeStar.'''),
('code', '''
sensitivity = []
for multiplier in (1, 2, 3):
    _, flags, keep, cutoff = difference_mask(before, after, valid, multiplier)
    sensitivity.append({"multiplier": multiplier, "cutoff": cutoff,
                        "flagged": int(flags.sum()), **binary_scores(flags, truth, keep)})
display(pd.DataFrame(sensitivity))
'''),
('markdown', '''## 3. Similar in feature space is different from nearby on a map

**Source:** Wu, [Satellite Embeddings](https://book.opengeoai.org/book/advanced/foundation-models/), “Similarity Search,” its coordinate plot, and “Training Classifiers on Embeddings.” A satellite embedding is a model-produced numeric description of an image or location. **Our six-number vectors are invented stand-ins**, not Clay, TESSERA or AlphaEarth outputs.

We replace `geoai.embedding_similarity(..., metric="cosine")` with explicit NumPy normalization and dot products. Cosine similarity compares direction in feature space. We exclude the query from its own results. The map shows where similar representations occur; it does not use geographic proximity to select them. The background coordinates are also invented.'''),
('code', '''
vectors, coords, reference_labels, test_strip = embedding_fixture()
query_index = 0
neighbors, similarities = similar_locations(vectors, query_index=query_index, top_k=5)
display(pd.DataFrame({"index": neighbors, "cosine_similarity": similarities,
                      "longitude": coords[neighbors, 0], "latitude": coords[neighbors, 1]}))
fig, ax = plt.subplots(figsize=(7, 5), layout="constrained")
ax.scatter(coords[:, 0], coords[:, 1], color="lightgray", label="Invented sites")
ax.scatter(coords[neighbors, 0], coords[neighbors, 1], color="blue", label="Feature neighbors")
ax.scatter(*coords[query_index], color="red", marker="*", s=170, label="Query")
ax.set(xlabel="Longitude", ylabel="Latitude", title="Invented representations: similar is not necessarily near")
ax.set_xticks(np.linspace(coords[:, 0].min(), coords[:, 0].max(), 4))
ax.set_aspect(1 / np.cos(np.deg2rad(coords[:, 1].mean())))
ax.legend()
plt.show()
'''),
('markdown', '''### Now fit a small classifier

This step actually fits a supervised model: **five-neighbor classification** predicts Class A or Class B from the invented vectors. It adapts the book's `geoai.train_embedding_classifier(method="knn", n_neighbors=5)` workflow to scikit-learn directly. We also replace its random split with a held-out eastern strip. The test labels never enter `.fit()`; the strip is kept out of parameter selection.

Class labels were invented by the fixture generator and have no disease or land-cover meaning. A successful fit demonstrates mechanics, not satellite-model quality or transfer to a new city. In practice, preserve separation by site and acquisition date, verify labels and compare a meaningful baseline. [Original embeddings notebook](https://colab.research.google.com/github/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/advanced/foundation-models.ipynb) supplies the full GeoAI/Hugging Face route.'''),
('code', '''
classifier = KNeighborsClassifier(n_neighbors=5, algorithm="brute", n_jobs=1)
classifier.fit(vectors[~test_strip], reference_labels[~test_strip])
prediction = classifier.predict(vectors)
test_accuracy = accuracy_score(reference_labels[test_strip], prediction[test_strip])
majority = int(np.argmax(np.bincount(reference_labels[~test_strip])))
baseline_accuracy = float(np.mean(reference_labels[test_strip] == majority))
print("Training / held-out sites:", int((~test_strip).sum()), "/", int(test_strip.sum()))
print(f"Invented test accuracy: {test_accuracy:.1%}; training-majority baseline: {baseline_accuracy:.1%}")
display(pd.DataFrame(confusion_matrix(reference_labels[test_strip], prediction[test_strip], labels=[0, 1]),
                     index=["Reference A", "Reference B"], columns=["Predicted A", "Predicted B"]))
fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
for ax, values, title in zip(axes, [reference_labels, prediction], ["Invented reference", "Fitted KNN predictions"]):
    points = ax.scatter(coords[:, 0], coords[:, 1], c=values, cmap="coolwarm", vmin=0, vmax=1, s=55)
    ax.scatter(coords[test_strip, 0], coords[test_strip, 1], facecolors="none", edgecolors="black", s=100, label="Held out")
    ax.set(xlabel="Longitude", ylabel="Latitude", title=title)
    ax.set_aspect(1 / np.cos(np.deg2rad(coords[:, 1].mean())))
    ax.legend()
    colorbar = fig.colorbar(points, ax=ax, ticks=[0, 1], shrink=0.7)
    colorbar.ax.set_yticklabels(["Class A", "Class B"])
plt.show()
'''),
('markdown', '''## 4. Carry the result into a mapping workspace

Download the GeoJSON and method card. Import the GeoJSON into [GeoLibre](https://web.geolibre.app/) or [RustGIS Web](https://web.rustgis.app/?blank), using Add Data or the application's file import. Style `predicted_class` and inspect `split` and `synthetic`. Changing the map style or switching to a globe does not improve the classifier. See [notebook 22](22_rustgis_geoai_bridge.ipynb) for a full transfer walkthrough.

**Potential health use:** image discovery, environmental-change screening and representation-based classification can help prepare candidate environmental evidence. These examples do not measure flood risk, vector habitat, HIV/TB burden or clinic access. Those questions require observed data, relevant outcomes and validation; the proposed transfer is this course's teaching interpretation, not a finding or endorsement by the book's author.'''),
('code', '''
data_path, method_path = export_result(coords, reference_labels, prediction, test_strip,
                                       n_neighbors=classifier.n_neighbors)
if sys.platform == "emscripten":
    display(FileLink(str(data_path)), FileLink(str(method_path)))
else:
    print("Exports:", data_path, method_path)
'''),
('markdown', '''## Sources, attribution and what changed

**Wu, Q. (2026). *GeoAI with Python: A Practical Guide to Open-Source Geospatial AI*. Independently published.** PDF ISBN 979-8993859729; print ISBN 979-8253507414. [Book and recommended citation](https://book.opengeoai.org/) · [source repository at reviewed revision](https://github.com/giswqs/GeoAI-Book/tree/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0).

Code adaptations follow the book's explicit [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) code-reuse statement. We credit Qiusheng Wu, link the originals and identify changes in each section. The upstream root LICENSE contains CC0; the [attribution notice](assets/geoai-book/ATTRIBUTION.md) records that difference and retains the book's code-attribution requirements. No book prose, figures, screenshots, datasets or model weights are reproduced. All plots here are newly computed from invented teaching data; explanations and schematic visuals are authored for this course.

The [provenance manifest](assets/geoai-book/provenance.json) identifies source files and cells. The [scikit-learn nearest-neighbors guide](https://scikit-learn.org/stable/modules/neighbors.html) documents the classifier. STAC background: [STAC specification](https://stacspec.org/en/about/stac-spec/). Package loading: [Pyodide](https://pyodide.org/en/stable/). Sources reviewed 4 December 2026.

**Explain the distinction:** STAC search selects metadata; a difference threshold applies a rule; cosine retrieval compares representations; KNN fits labeled examples. Only the last operation fits a model in this notebook. A foundation model would have produced real embeddings earlier in the full upstream workflow.'''),
]


def build(check=False):
    target = NOTEBOOKS / (STEM + '.ipynb')
    prior = json.loads(target.read_text(encoding='utf-8')) if target.exists() else {}
    old = {c.get('id'): c for c in prior.get('cells', [])}
    cells = []
    for i, (kind, content) in enumerate(AUTHORED):
        source = textwrap.dedent(content).strip() + '\n'
        identifier = f'geoai-book-23-{i:02d}'
        cell = {'cell_type': kind, 'id': identifier, 'metadata': {}, 'source': source.splitlines(True)}
        if kind == 'code':
            cell.update(execution_count=None, outputs=[])
        previous = old.get(identifier)
        if previous and previous['cell_type'] == kind and ''.join(previous['source']) == source:
            cell = previous
        cells.append(cell)
    notebook = {'cells': cells,
                'metadata': {**prior.get('metadata', {}),
                    'kernelspec': {'display_name': 'Python 3 (ipykernel)', 'language': 'python', 'name': 'python3'},
                    'cognition': {'synthetic': True},
                    'geoai_book': {'author': 'Qiusheng Wu', 'code_license': 'CC-BY-4.0',
                        'revision': '245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0'}},
                'nbformat': 4, 'nbformat_minor': 5}
    write_or_check(target, json.dumps(transform(notebook, '23', target.name), ensure_ascii=False, indent=1)+'\n', check)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    build(args.check)
    print('Verified' if args.check else 'Built', 'attributed GeoAI Book browser examples')
