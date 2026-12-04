# Learn from GeoAI with Python

**Qiusheng Wu's [GeoAI with Python](https://book.opengeoai.org/) provides the source examples for this companion lesson.** We bring selected code into a small browser exercise and link to the author's complete workflows. Start with [notebook 23](../notebooks/23_geoai_book_browser_examples.ipynb), or [launch it in JupyterLite](https://jltobias.github.io/JupyterLite-GeoLibre-RustGIS-GeoAI/lite/lab/index.html?path=23_geoai_book_browser_examples.ipynb).

**Citation:** Wu, Q. (2026). *GeoAI with Python: A Practical Guide to Open-Source Geospatial AI*. Independently published. PDF ISBN 979-8993859729; print ISBN 979-8253507414. [Book](https://book.opengeoai.org/) · [reviewed code revision](https://github.com/giswqs/GeoAI-Book/tree/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0). Adapted code is credited under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); [changes and source-cell attribution](../notebooks/assets/geoai-book/ATTRIBUTION.md) accompany the notebook and helper.

## A short route from data to evidence

![Four original teaching panels show metadata discovery, a pixel difference rule, classification with a held-out test and export with attribution.](../notebooks/assets/learning/23/infographic.svg)

**Read the picture:** discovery chooses candidate data; comparison applies a transparent rule; classification fits labeled examples; explanation records what the result can support. Only the classifier is fitted in this lesson. The schematic is original course artwork, not a figure from Wu's book. [Watch the captioned walkthrough](https://jltobias.github.io/JupyterLite-GeoLibre-RustGIS-GeoAI/lite/files/assets/learning/23/watch.html).

| Source example by Wu | What notebook 23 runs | What changes for the browser |
|---|---|---|
| [Downloading Remote Sensing Data](https://book.opengeoai.org/book/data/download-data/): STAC search and asset inspection | Collection, study-area, date and cloud filters on invented metadata; optional live metadata request | Default input is a local fixture; optional `pyfetch` is asynchronous; no large asset download |
| [Change Detection](https://book.opengeoai.org/book/core-tasks/change-detection/): image differencing | Array subtraction, a standard-deviation threshold and known-fixture error counts | Invented aligned pixels replace Landsat files; missing/cloud pixels are excluded; this is a rule, not ChangeStar |
| [Satellite Embeddings](https://book.opengeoai.org/book/advanced/foundation-models/): similarity search and classification | Cosine ranking, a coordinate plot and five-neighbor classification | Invented 6D vectors replace pretrained embeddings; NumPy and scikit-learn replace full GeoAI helpers; a spatial strip is held out for testing |

The default inputs are **invented teaching data**, created with seed 42. They are not a sample of the author's results and are not observations of Knoxville or any health program. Package loading may require internet. The live STAC switch is optional, reports failures explicitly and does not substitute fixture records for a failed service response.

## 1. Find a candidate image

The STAC recipe asks for Sentinel-2 acquisitions intersecting a small Knoxville bounding box during summer 2025, with scene cloud cover below ten percent. This adapts the source chapter's search parameters. The local fixture lets a learner predict which records should survive each filter. A matching footprint establishes coverage metadata; it does not establish usable pixels inside the study area. See [STAC discovery](../platforms/stac-discovery.md) and [lab 08](../notebooks/08_stac_geoai_footprints.ipynb).

**Try it:** raise the cloud cutoff. Explain why an additional candidate might be less useful even though it matches the search. A metadata filter is not a trained classifier.

## 2. Explain a changed pixel

The code subtracts aligned before/after arrays and flags unusually large absolute differences according to a chosen threshold. This adapts the book's image-differencing code; the fixture, validity checks and error table are local additions. [Lab 13](../notebooks/13_astra_vision_change.ipynb) offers another controlled exercise in change masks and errors.

**Try it:** compare one, two and three standard deviations. Describe a false positive, a false negative and an excluded pixel. A flag could reflect acquisition conditions or preprocessing; it does not by itself identify a flood, damaged building or disease exposure. IoU here checks a known invented edit, not performance on real imagery.

## 3. Fit a model and keep an honest test

Real satellite embeddings describe imagery using vectors learned by a model. Our stand-ins make the downstream operations easy to inspect. Cosine retrieval asks which vectors are similar; coordinates show where those vectors sit. The classifier then fits labels from the training area and predicts a held-out strip. Its test accuracy is compared with a training-majority baseline.

**Try it:** explain why similar feature vectors can be far apart on a map. Explain why changing a basemap cannot improve a trained model's evidence. High accuracy on invented features does not establish transfer to a new geography, season or sensor. Keep real acquisition/site groups separate during validation.

Export the result and its method card to [GeoLibre](../platforms/geolibre.md) or [RustGIS](../platforms/rustgis.md). [Notebook 22](../notebooks/22_rustgis_geoai_bridge.ipynb) explains the GeoJSON handoff. The export retains `synthetic`, training/test membership, reference class and prediction.

## Continue to the full GeoAI workflows

These routes open the author's original notebooks at the reviewed source revision. Follow their environment setup and dataset terms. They have not been converted into Pyodide lessons or validated by running their full training pipelines here.

| Goal | Original notebook | Runtime distinction |
|---|---|---|
| Search and download actual imagery | [Remote-sensing data in Colab](https://colab.research.google.com/github/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/data/download-data.ipynb) | Full Python, geospatial libraries and network data access |
| Compare traditional differences with a neural change model | [Change detection in Colab](https://colab.research.google.com/github/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/core_tasks/change-detection.ipynb) | ChangeStar uses a separate model and weights; browser thresholding does not run it |
| Work with model-produced representations | [Satellite embeddings in Colab](https://colab.research.google.com/github/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/advanced/foundation-models.ipynb) | Data downloads and full GeoAI dependencies; some routes also require service credentials |
| Explore building or surface-water segmentation | [Semantic segmentation in Colab](https://colab.research.google.com/github/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/core_tasks/semantic-segmentation.ipynb) | Linked further study only; no segmentation code, imagery or trained outputs copied into this lesson |

See [notebook 06](../notebooks/06_geoai_compatibility.ipynb) before deciding which environment to use. The GeoAI method family, the `geoai-py` software package and this browser teaching adaptation are distinct things.

## Connect the technique to a health question

For climate and health, these techniques could help assemble candidate imagery or screen environmental changes before an analyst investigates exposure and service disruption. For HIV/TB and other programs, they could support preparation of environmental or settlement context alongside verified program data. Those are proposed teaching transfers, not findings of this notebook or validated program recommendations. Consult the [climate–health](../geoai/climate-health.md), [HIV/TB](../geoai/hiv-tb.md) and [outbreak](../geoai/outbreaks.md) chapters for the additional data and evaluation needed. Satellite similarity is not similarity in disease burden or service need.

## Attribution and reuse

The [source manifest](../notebooks/assets/geoai-book/provenance.json) records the exact revision, file identifiers, source cells and modifications. The book's homepage and README specify **CC BY 4.0 for code**; its root LICENSE contains CC0. We record both and retain the book's explicit code-credit requirements. The repository's general MIT notice does not replace source-specific attribution. No copyrighted book prose, illustrations, screenshots, source datasets or weights are reproduced. New explanations, synthetic fixtures and schematic media are authored for this course; calculated plots show only our fixture results. Sources reviewed **4 December 2026**. See the [reference register](../references.md).
