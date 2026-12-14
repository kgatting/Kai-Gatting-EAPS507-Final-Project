# Ocean Temperature Changes Around the Hawaiian Islands (1982–2025)

**Kai Gatting | EAPS 50700 Final Project**

Repository: [Kai-Gatting-EAPS507-Final-Project](https://github.com/kgatting/Kai-Gatting-EAPS507-Final-Project)

## Question and main findings

How did sea surface temperatures around the main Hawaiian Islands change between 1982 and 2025?

This project uses NOAA OISST v2.1 monthly data and Python with xarray. The regional temperature trend is **+0.178 °C per decade**. The 2016–2025 average was **25.947 °C**, compared with **25.287 °C** in 1982–1991, a difference of **+0.660 °C**. All twelve calendar months were warmer in the later decade. These are descriptive results. No formal statistical significance test or causal attribution is performed.

## Project files

| File or folder | Purpose |
|---|---|
| `notebooks/final_analysis.ipynb` | Main notebook with the question, analysis, figures, and interpretation |
| `src/analysis_tools.py` | Reusable functions imported by the notebook |
| `tests/test_analysis_tools.py` | Unit tests for the analysis functions |
| `scripts/` | Download and analysis code used by the notebook |
| `figures/` | Four scientific figures and their captions |
| `data/` | Data-access instructions, source metadata, and processed results |
| `outputs/` | Numerical summaries and saved validation results |
| `requirements.txt` and `requirements-lock.txt` | Required packages and recorded package versions |
| `docs/references.md` | Scientific and data references |

## Running the project in Jupyter

Download or clone the full repository. Keep its folders together because the notebook imports code from `src/` and `scripts/`.

For the course workflow, use the assigned Jupyter kernel: **Python (My eaps227-2026 Kernel)**. The requirements files document the project's Python dependencies.

1. Open `notebooks/final_analysis.ipynb`.
2. Select **Python (My eaps227-2026 Kernel)**.
3. Restart the kernel and run all cells from beginning to end.
4. Check that all cells finish without errors and that the figures and test results appear. Save the notebook with its outputs.

The notebook downloads missing inputs, recreates figures and result tables, and runs the tests. Internet access is needed for the first download. Existing inputs are reused. Raw NetCDF and coastline files are excluded from Git; access instructions and source metadata are retained in `data/`.

The notebook runs the unit tests near the end, so a separate terminal command is not needed for this workflow.

## Data and methods

The data contain monthly sea surface temperature in degrees Celsius on a 0.25° grid. The analysis covers 18–23°N and 162–153°W, January 1982 through December 2025. There are 528 monthly fields and 708 ocean cells with complete coverage. Twelve cells are excluded because they are missing throughout the record.

xarray subsets the region, applies a fixed ocean mask, and calculates averages and anomalies. Regional means use cosine(latitude) weights to account for grid-cell area. Annual means weight months by their number of days. Anomalies use a 1991–2020 baseline.

A least-squares fit describes the trend across 44 annual values. The decade comparison gives each annual mean equal weight. Smaller and larger regional boxes provide a sensitivity check, with trends near +0.177 °C per decade.

## Validation

The suite contains 18 tests covering normal inputs, expected errors, vectorized calculations, missing data, and calendar weighting. Eight additional checks examine data coverage, coordinates, temperature ranges, masks, averages, anomalies, and trends. Saved validation results are in `outputs/`. These are code and calculation checks, not statistical significance tests.

## Figures

1. Annual regional temperature anomalies and the 1982–2025 trend.
2. Seasonal temperature comparisons between the first and last decades.
3. Spatial differences between 2016–2025 and 1982–1991.
4. The study region and its 1991–2020 mean sea surface temperature.

Figures are saved as PNG and PDF files. Captions are included in the notebook and `figures/figure_captions.md`.

## Limitations and next step

The region includes open ocean, and the grid cannot resolve individual bays, reefs, or shorelines. Monthly averages conceal short heat events. OISST interpolates observations and includes adjustments; changes in observing systems and processing can affect consistency. Natural climate variability also affects the comparisons.

The analysis does not quantify observational uncertainty or establish a cause. The regional sensitivity check is not a confidence interval. A useful next step is comparison with independent coastal measurements and daily temperatures.

## Sources and assistance

Temperature data: NOAA OISST v2.1 monthly means through NOAA PSL and ERDDAP. Coastline: Natural Earth.

See `data/README.md` for data-access instructions and `docs/references.md` for source URLs and scientific references.

Code, calculations, and draft materials were prepared with assistance from ChatGPT (Codex).
