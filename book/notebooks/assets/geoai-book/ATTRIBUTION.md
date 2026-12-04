---
orphan: true
---

# GeoAI Book code attribution

**Original author:** Qiusheng Wu.

**Reference:** Wu, Q. (2026). *GeoAI with Python: A Practical Guide to Open-Source Geospatial AI*. Independently published. PDF ISBN 979-8993859729; print ISBN 979-8253507414. [Book and recommended citation](https://book.opengeoai.org/).

**Reviewed source:** [giswqs/GeoAI-Book, revision 245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0](https://github.com/giswqs/GeoAI-Book/tree/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0), accessed 4 December 2026. Cell numbers below are zero-based indices in that revision's notebook JSON, not execution counts.

| Original code | Local adaptation | Changes |
|---|---|---|
| [Downloading Remote Sensing Data](https://github.com/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/data/download-data.ipynb), cells 6, 8 | Notebook 23 section 1; `search_recipe`, `select_items` | Retain area, collection and cloud/date criteria; use invented records by default, exclude unknown cloud values, add a bounded optional asynchronous browser GET; no imagery downloads |
| [Change Detection](https://github.com/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/core_tasks/change-detection.ipynb), cells 2, 3 | Notebook 23 section 2; `difference_mask` | Replace Landsat/rasterio inputs with invented arrays; retain subtraction and standard-deviation threshold; add explicit valid-pixel checks, fixture truth, error counts and threshold sensitivity; no ChangeStar inference |
| [Satellite Embeddings](https://github.com/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/book/advanced/foundation-models.ipynb), cells 23, 24, 28, 29 | Notebook 23 section 3; `similar_locations` and KNN code | Replace Clay/Hugging Face data with invented 6D vectors; implement cosine ranking in NumPy, exclude self-matches and reject zero vectors; use scikit-learn KNN directly; replace random splitting with a spatial holdout and add a baseline |

The code adaptations in `23_geoai_book_browser_examples.ipynb`, its generator `scripts/build_geoai_book_lesson.py`, and `geoai_book_examples.py` retain this attribution under [Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/). [License legal text](https://creativecommons.org/licenses/by/4.0/legalcode.en). The book's [explicit code licensing statement](https://book.opengeoai.org/#licensing-and-copyright) and [README at the reviewed revision](https://github.com/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/README.md) specify CC BY 4.0. Its [root LICENSE](https://github.com/giswqs/GeoAI-Book/blob/245f4ecdeac0a19cdf89713f3dbcb6fd93daebb0/LICENSE) contains CC0; this discrepancy is recorded rather than used to omit the book's requested attribution. The repository's general MIT license does not replace these source-specific notices.

**Local additions:** fixture generators, checks, validation metrics, export method card, explanations, code-reading guides and schematic media are prepared for this course. Fixture values, class names and coordinates are invented. New plots are computed from those values. They are not reproductions of the book's figures or reported results.

No copyrighted book prose, illustrations, screenshots, external datasets or model weights are redistributed. Source chapter names and bibliographic details identify the material used. The full-scale upstream notebooks remain linked separately. No endorsement by Qiusheng Wu or the upstream projects is implied. Preserve this notice, source links and change descriptions when redistributing adaptations.
