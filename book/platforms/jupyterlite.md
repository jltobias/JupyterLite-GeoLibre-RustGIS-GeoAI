# What is JupyterLite?

**JupyterLite is a notebook workbench that runs in your web browser.** A notebook combines an explanation, executable code and its results in one document. In this site, Python runs through **Pyodide**, a WebAssembly-based Python runtime: you do not need to install desktop Python or connect to a separate Python server to start the lessons. The website still has to be hosted and its resources downloaded. See the [JupyterLite introduction](https://jupyterlite.readthedocs.io/en/stable/) and [Pyodide overview](https://pyodide.org/en/stable/).

Think of complementary roles: **JupyterLite is the workbench; [GeoLibre](geolibre.md) and [RustGIS](rustgis.md) are mapping workspaces; [GeoAI](../geoai/primer.md) describes the analytical methods.** Opening a mapping application does not, by itself, perform AI.

The interface and deployment screenshots below come from James L. Tobias's *JupyterLite: Geospatial Data Science and Global Health*, presented **10 July 2026**. They are historical illustrations, not screenshots of this site's current interface. The ecosystem graphic was supplied as an updated replacement on **4 December 2026**, adding RustGIS, GeoAI and terrio. Each figure has its own caption, reading guide and provenance.

## Read the interface before running code

![JupyterLite interface with a file browser on the left, notebook code and plot output in the middle, and a launcher of available kernels on the right.](../assets/platforms/jupyterlite-interface.png)

*Figure JL1 — Presentation slide 11. JupyterLite interface/documentation screenshot, credited to the JupyterLite Contributors. Source: [JupyterLite documentation](https://jupyterlite.readthedocs.io/en/stable/). Reproduced from the supplied presentation without changing the embedded image. [Open full-size graphic](../assets/platforms/jupyterlite-interface.png).*

**Read the picture:** the left panel holds files; the middle shows a notebook; a code cell produces the plot beneath it. The launcher on the right offers kernels available in that particular deployment, not a promise that every pictured language is installed here. This repository uses the **Python (Pyodide)** kernel.

| Word you will meet | Meaning in this book | What you do |
|---|---|---|
| Notebook (`.ipynb`) | A document containing ordered cells | Open a lab from the file browser |
| Markdown cell | An explanation, heading, image or link | Read it before running the next cell |
| Code cell | Instructions written in Python | Select it and press **Shift+Enter** |
| Kernel | The running interpreter that remembers variables | Wait for setup; restart for a fresh calculation |
| Output | A result such as a table, chart or map | Inspect it; an attractive output is not proof of accuracy |

JupyterLite resembles server-backed JupyterLab, but its computation and file storage have different boundaries. See [using a JupyterLite deployment](https://jupyterlite.readthedocs.io/en/stable/quickstart/using.html).

## How can Python run in a browser?

![Updated JupyterLite ecosystem: a URL opens Python through Pyodide and WebAssembly; GeoLibre and RustGIS provide mapping workspaces, terrio provides geospatial data tools, and GeoAI connects analysis to shared learning and global-health applications.](../assets/platforms/updates/jupyterlite-ecosystem-rustgis.png)

*Figure JL2 — Updated ecosystem graphic supplied by the repository owner, 4 December 2026, replacing the displayed slide 19 illustration. The supplied image is reproduced unchanged; a separate illustrator and reuse license are not specified. Project names and logos remain those of their respective projects. This is a conceptual overview, not a software dependency specification or a list of packages installed in this site. [Open full-size graphic](../assets/platforms/updates/jupyterlite-ecosystem-rustgis.png). See the [replacement image provenance](../assets/platforms/updates/provenance.json).*

**Read the picture:** begin at **Access** on the left. Follow the browser runtime across the top; the right-hand column shows related tools for interaction and mapping. The middle groups Python packages and geospatial capabilities. The bottom shows how results can become shared lessons, maps and potential global-health benefits. The numbered areas describe roles in an ecosystem: opening JupyterLite does not automatically launch or install every pictured tool.

| Addition in the updated graphic | What it contributes | Where to explore it |
|---|---|---|
| RustGIS | A separate GIS workspace, with a Rust/WebAssembly browser edition | [What is RustGIS?](rustgis.md) and [notebook 22](../notebooks/22_rustgis_geoai_bridge.ipynb): export a GeoAI result as GeoJSON and open it in another map workspace |
| terrio | Rust-based tools for reading, writing and transforming raster, vector and point-cloud data, with Python and JavaScript/WebAssembly interfaces | [terrio source and documentation](https://github.com/opengeos/terrio); this graphic introduces a companion capability, not a terrio installation in these notebooks |
| GeoAI | Methods that learn from data with geographic context; the pictured GeoAI Python project also offers imagery workflows | [The GeoAI primer](../geoai/primer.md) and [notebook 06](../notebooks/06_geoai_compatibility.ipynb) explain which examples run in this browser and which need a full Python environment |

For this repository, the practical sequence is:

1. **Load the site:** your browser downloads the JupyterLite application and the published notebooks.
2. **Start Python:** the Pyodide kernel runs on your device using WebAssembly, a browser-supported execution format.
3. **Load compatible packages:** notebook setup installs or loads the tools needed by that lesson.
4. **Run and inspect:** Python computes tables or features; a chart, GeoLibre view or exported RustGIS layer makes the results visible.
5. **Keep your work:** download the notebook and any exported files you want to preserve.

```{admonition} Understand the runtime boundaries
:class: note

**Compiled packages are possible.** NumPy, pandas and SciPy include compiled components. The updated graphic's “Python + compatible Wasm builds” label captures this distinction: Pyodide supplies compatible WebAssembly builds; an arbitrary desktop binary wheel will not work. See [Pyodide](https://pyodide.org/en/stable/).

**Packaging routes are not one installation chain.** In this site's Pyodide kernel, `micropip` installs compatible Python packages. The diagram's Emscripten-forge branch represents another part of the browser-Python ecosystem, not a command that `micropip` automatically executes. JupyterLite also supports separately configured Xeus kernels. See [Pyodide package installation](https://jupyterlite.readthedocs.io/en/stable/howto/pyodide/packages.html) and [kernel choices](https://jupyterlite.readthedocs.io/en/stable/quickstart/using.html#kernels).

**Companion tools have their own runtimes.** RustGIS Web runs in a separate browser app; its native Python bindings are a different route. terrio's WebAssembly support does not establish that its Python package can be installed in this site's Pyodide kernel. The pictured GeoAI project's full imagery workflows use a full Python environment; the browser lessons use their documented compatible methods. See [RustGIS runtime choices](rustgis.md), [terrio](https://github.com/opengeos/terrio) and [GeoAI compatibility](../notebooks/06_geoai_compatibility.ipynb).

**Offline, secure and equitable are design goals, not automatic guarantees.** Live STAC services, package downloads and this site's hosted GeoLibre viewer need connectivity. Test any intended offline workflow explicitly, and consider device capacity, accessibility and data governance.
```

## Reading, running and publishing are different activities

![JupyterLite deployment documentation shows GitHub Pages setup beside a GitHub repository template; this is the publisher's workflow, not the learner's notebook session.](../assets/platforms/jupyterlite-deployment.png)

*Figure JL3 — Presentation slide 17. Screenshot of [JupyterLite's GitHub Pages deployment guide](https://jupyterlite.readthedocs.io/en/stable/quickstart/deploy.html), credited to the JupyterLite Contributors; GitHub interface elements retain their respective ownership. An incidental advertisement in the original screenshot is not an endorsement by this book. [Open full-size graphic](../assets/platforms/jupyterlite-deployment.png).*

**Read the picture:** this is the publisher's side of the work. A repository stores source files; a build creates a static website; GitHub Pages serves it to readers. A learner can open the published lessons without a GitHub account. Updating the public lessons is a separate repository-and-deployment operation. See the [deployment guide](https://jupyterlite.readthedocs.io/en/stable/quickstart/deploy.html).

| Activity | Where it happens in this project | What changes |
|---|---|---|
| Read | This Jupyter Book | Nothing is executed by reading a page |
| Experiment | [The live JupyterLite lab](https://jltobias.github.io/JupyterLite-GeoLibre-RustGIS-GeoAI/lite/lab/index.html) | Your browser's editable notebook and kernel state |
| Preserve | Download action and notebook exports | Files you deliberately save to your device |
| Publish | Source repository, commit/push, Pages workflow | The shared book and the notebooks offered to future readers |

**Saving in JupyterLite does not commit or push to GitHub.** Browser storage can be cleared or evicted, so download important work. An existing browser copy may also hide a newly published version. Back up your edits before replacing that copy; do not clear browser storage as a first troubleshooting step. See [JupyterLite's content and local-copy behavior](https://jupyterlite.readthedocs.io/en/stable/howto/content/files.html).

## Your first safe experiment

Open [lab 00: GeoLibre quickstart](../notebooks/00_geolibre_quickstart.ipynb), then use its live launch link. Read each explanation, run the setup cells in order, and wait for the first map. Toggle one layer off and on. Ask: **did I change the data, the calculation, or only what is visible?** Changing visibility is mapping, not model training.

Next, use the [notebook method atlas](../geoai/notebook-atlas.md) to find a lesson that fits a model. Compare that learned result with a simple rule or a direct observation. The value of this workbench is that a learner can inspect and rerun the steps behind an answer; it does not establish that an answer is valid for a health program.

If a cell fails, distinguish the failure before changing the analysis:

- **`NameError`:** a required import or earlier setup cell may not have run. Restart the kernel and run from the top after saving your work.
- **Network/CORS error:** a remote service may be unreachable or may not permit browser requests. Increasing a timeout does not grant access. Read the fallback guidance in [lab 07](../notebooks/07_stac_browser_catalogs.ipynb).
- **Package or resource error:** browser-compatible builds, memory and network availability limit what can run. Use [lab 06](../notebooks/06_geoai_compatibility.ipynb) to identify when a full Python environment is needed. See also [JupyterLite troubleshooting](https://jupyterlite.readthedocs.io/en/stable/troubleshooting.html).

**Browser-based does not mean every action stays private.** Our maps embed an external GeoLibre viewer, and notebooks contact the data services they identify. Do not upload patient records, credentials or other confidential information into these public teaching workflows. Review the code and destination before transmitting data.

## Citation and graphic credits

Cite **JupyterLite Contributors, *JupyterLite***, with the [official documentation](https://jupyterlite.readthedocs.io/en/stable/) and the version used. Cite **Pyodide contributors, *Pyodide*** separately when describing the Python runtime. JupyterLite is distributed under the [BSD 3-Clause license](https://github.com/jupyterlite/jupyterlite/blob/main/LICENSE); the retained notice is available in [this book's asset directory](../assets/platforms/JUPYTERLITE-LICENSE.txt).

Presentation source for **JL1 and JL3**: **Tobias, J. L. (2026, July 10). *JupyterLite: Geospatial Data Science and Global Health* [Presentation], slides 11 and 17.** These graphics were extracted from the supplied PPTX and cross-checked against the corresponding PDF. The [presentation provenance manifest](../assets/platforms/provenance.json) records original slide numbers, image members, dimensions and SHA-256 checksums; it also preserves the archived slide 19 ecosystem illustration.

Replacement source for **JL2**: **Repository-owner-supplied artwork (2026, December 4). *JupyterLite Ecosystem: Python in the Browser for Learning & Global Health — Expanded with RustGIS, GeoAI, and terrio*.** The [replacement provenance manifest](../assets/platforms/updates/provenance.json) records the exact supplied file's checksum and dimensions separately from the July presentation. Supply of the artwork does not establish illustrator authorship or a new open license. Software, documentation and logo creators retain their respective credits. See [RustGIS creators and citation](rustgis.md), [GeoLibre credits](geolibre.md), [terrio's source, acknowledgements and license](https://github.com/opengeos/terrio), and the [GeoAI project](https://opengeoai.org/). The terrio source was consulted on **4 December 2026**; its inclusion illustrates the wider ecosystem rather than a tested dependency of these lessons.

**Continue:** [What is GeoLibre?](geolibre.md) → [What is GeoAI?](../geoai/primer.md) → [first steps with Python](../learning-guide.md).
