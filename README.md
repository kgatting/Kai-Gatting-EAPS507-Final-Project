# Ocean temperature changes around the Hawaiian Islands, 1982-2025

EAPS 50700 final project - Reproducible Geoscience Data Analysis

**Question:** How did sea surface temperatures around the main Hawaiian Islands
change between 1982 and 2025?

The analysis uses real NOAA OISST v2.1 monthly data. The regional trend is
**+0.178 degrees C per decade**. The 2016-2025 decade averaged **25.947 degrees C**,
compared with **25.287 degrees C** in 1982-1991, a difference of **+0.660 degrees C**.
All twelve calendar months were warmer in the later decade. These are descriptive
regional results. The project does not perform a formal significance test or
attribute the change to a specific cause.

## Start here

- `docs/Hawaii_SST_Final_Report.pdf` is the concise scientific report.
- `notebooks/final_analysis.ipynb` is the executed notebook with code and outputs.
- `presentation/Hawaii_SST_Presentation.pptx` has editable slide text and speaker notes.
- `presentation/Hawaii_SST_Speaking_Script.pdf` is a timed script for an 8-10 minute recording.
- `SUBMISSION_GUIDE.md` explains the remaining publishing and recording steps.

## Setup

Use Python 3.12. From the project root:

```bash
python -m venv .venv
```

Activate the environment on macOS/Linux with `source .venv/bin/activate`, or on
Windows PowerShell with `.venv\Scripts\Activate.ps1`. Then:

```bash
python -m pip install -r requirements.txt
python -m ipykernel install --user --name hawaii-sst --display-name "Hawaii SST"
```

`requirements-lock.txt` records the exact directly used package versions in the
tested environment. The broader `requirements.txt` supports normal installation.
Internet access is needed for the first data download if the raw snapshot was not
included. Opening the notebook requires Jupyter or VS Code with notebook support.

## Run in order

```bash
python scripts/download_data.py
python -m pytest -q
python scripts/run_analysis.py
python scripts/execute_notebook.py
```

Alternatively, open `notebooks/final_analysis.ipynb`, select the installed kernel,
restart it, and run every cell in order. The notebook finds the project root
relative to its current folder. No machine-specific paths or credentials are
needed. Executing the notebook recreates the figures and result tables.
The report and slides are already supplied. Their source builders are included
under `scripts/` for transparency and optional regeneration, with separate
document-generation dependencies described there.
The notebook executor uses a fresh in-process IPython shell, which avoids local
kernel sockets blocked by the preparation host. Every cell executes in order and
retains real outputs. The same notebook can run normally in Jupyter. The optional
PDF builder needs `reportlab` and `pillow`; the optional slide builder uses the
artifact authoring runtime and its presentations skill path. Editing the supplied
PowerPoint does not require those authoring dependencies.

## Study design

The main box covers 18-23 degrees N and 162-153 degrees W at the original
0.25-degree grid spacing. There are 528 monthly fields and 708 complete ocean
cells. All 12 excluded cells are missing throughout the record. Longitude is
converted from the source's 0-360 convention to -180..180, and xarray selects the
analysis rectangle from a slightly larger downloaded envelope.

The regional mean uses cosine(latitude) weights on a fixed complete-ocean mask.
Calculations accumulate in 64-bit precision. Calendar-day weights combine the
twelve monthly means into annual means. Each annual value contributes equally
to its ten-year comparison period. Annual anomalies subtract the 1991-2020 mean
annual SST. Monthly anomalies subtract the corresponding calendar month's
1991-2020 climatology. A least-squares fit over all 44 annual values supplies a
descriptive trend, and gridded decade differences show the spatial pattern.

The first and last decades have equal lengths and were chosen before examining
the results. Smaller and larger regional boxes yield trends of +0.177 and +0.177
degrees C per decade, close to the main result. This is a domain sensitivity
check, not an uncertainty confidence interval.

## Validation

The suite contains **18 passing tests**, including known-answer cases, invalid
inputs, vectorized calculations, leap-year weighting, missing-data behavior, and
float32 source accumulation. The pipeline also runs **eight real-data checks**:
time coverage, coordinate/range checks, a fixed valid mask, an independent spatial
mean, zero-mean baseline monthly anomalies, an independent fitted slope, agreement
between regional and gridded trends, and an independent calendar-weighted mean.
Logs are in `outputs/`. None of the code tests are statistical significance tests.

## Figures

1. Annual regional SST anomalies and the 1982-2025 trend.
2. Seasonal climatologies for the first and last decades and their differences.
3. Gridded difference between 2016-2025 and 1982-1991.
4. Study area with 1991-2020 mean SST.

Each figure is provided as PNG and PDF. Full captions are in
`figures/figure_captions.md` and the notebook/report.

## Limitations

The rectangle includes substantial open ocean, and 0.25-degree cells cannot
resolve every bay, reef, or shoreline. Monthly averaging conceals short heat
events. A fixed, complete-coverage mask removes missing cells, while the underlying
OISST product already interpolates observations and incorporates adjustments.
The product's changes in observing systems and processing can affect consistency.
Natural climate variability influences annual values and decade comparisons.
This single dataset and descriptive fit do not separate those influences or
establish a cause. The domain test does not quantify observational uncertainty.
A useful next step is comparison with independent coastal measurements and daily
SST for heat-event duration.

## Git and data

The archive preserves this project's local Git history, with real commits made
as code, analysis, and presentation materials developed. The repository has no
configured remote and has not been uploaded to GitHub. The notebook uses the
small local raw snapshot or downloads it when absent. Raw data and coastline
files are ignored by Git; access instructions and checksums are tracked.
Do not add the virtual environment to Git.

## Sources and assistance

Data: NOAA OISST v2.1, distributed as monthly means by NOAA PSL/ERDDAP.
See `data/README.md`, `docs/references.md`, and the recorded download provenance
for source URLs and methodological references. Map land geometry: Natural Earth.

Code, calculations, and draft materials were prepared with assistance from
ChatGPT (Codex). The student should review the analysis, understand the functions
and limitations, and prepare their own recorded presentation before submission.
