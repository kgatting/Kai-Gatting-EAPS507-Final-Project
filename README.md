# Ocean Temperature Changes Around the Hawaiian Islands (1982-2025)

**Kai Gatting EAPS 50700 Final Project**

Repository: [Kai-Gatting-EAPS507-Final-Project](https://github.com/kgatting/Kai-Gatting-EAPS507-Final-Project)

## Question and Main Findings

How did sea surface temperatures around the main Hawaiian Islands change between 1982 and 2025?

This project uses NOAA OISST v2.1 monthly data and Python with xarray. The regional temperature trend is +0.178 °C per decade. Where the 2016-2025 average was 25.947 °C, compared to 25.287 °C in 1982-1991, which is a difference of +0.660 °C. Therefore, all 12 months were warmer in the later decade. In addition, these are my descriptive results and no formal statistical significance test or causal attribution was performed.

## Project Files

| File or Folder | Purpose |
|---|---|
| `final_analysis.ipynb` | Main Notebook with the Question, Analysis, Figures, and Interpretation |
| `src/analysis_tools.py` | Imported Reusable Functions |
| `tests/test_analysis_tools.py` | Analysis Functions Unit Tests |
| `figures/` | Four Scientific Figures and Captions |
| `data/` | Data-Access Instructions, Source Metadata, and Processed Results |
| `data/processed/` | Numerical Results Saved by the Notebook |
| `requirements.txt` | Required Python Packages |
| `docs/references.md` | Scientific and Data References |

## Running the Project in Jupyter Notebook

Download the full repository and keep its folders together because the notebook imports code from the `src/` and `tests/` folders.

Use **Python (My eaps227-2026 Kernel)**. The requirements file documents the project's Python dependencies.

1. Open `final_analysis.ipynb`.
2. Select **Python (My eaps227-2026 Kernel)**.
3. Restart the kernel and run all cells from beginning to end.
4. Check that all cells finish without errors and that the figures and test results appear and save the notebook with its outputs.

The regional input file is included as `data/hawaii_oisst_monthly_1982_2025.nc` (approximately 3 MB), so running the analysis does not require a data download. The notebook recreates the figures and result tables and runs the tests. Data-access instructions and the source checksum are in `data/README.md`.

The notebook runs the unit tests near the end, so a separate terminal command is not needed for this workflow!

## Data and Methods

The data contain monthly sea surface temperature in degrees Celsius on a 0.25° grid. Where the analysis covers 18-23°N and 162-153°W from January 1982 to December 2025. There are 528 monthly fields and 708 ocean cells with complete coverage. In addition, 12 cells are excluded because they are missing throughout the record.

Xarray subsets the region, applies a fixed ocean mask, and calculates the averages and anomalies. Where regional means use cosine(latitude) weights to account for the grid-cell area. Also, annual means weight months by their number of days and the anomalies use a 1991-2020 baseline.

A least-squares fit best describes the trend across all 44 annual values and the decade comparison gives each annual mean a equal weight. In addition, smaller and larger regional boxes provide a sensitivity check with trends near +0.177 °C per decade.

## Validation

The suite contains 18 tests covering normal inputs, expected errors, vectorized calculations, missing data, and calendar weighting. Where eight additional checks examine data coverage, coordinates, temperature ranges, masks, averages, anomalies, and trends. The validation results appear in `final_analysis.ipynb`. These are code and calculation checks, not statistical significance tests.

## Figures

1. Annual regional temperature anomalies and the 1982-2025 trend
2. Seasonal temperature comparisons between the first and last decades
3. Spatial differences between 2016-2025 and 1982-1991
4. The study region and its 1991-2020 mean sea surface temperature

Figures are saved as PNG and PDF files and captions are included in the notebook and `figures/figure_captions.md`

## Limitations and Next Steps

The region includes the open Pacific ocean, and the grid cannot resolve individual bays, reefs, or shorelines. Also monthly averages conceal short heat events. OISST interpolates observations and includes adjustments, which are changes in observing systems and processing can affect consistency. Finally, natural climate variability also affects the comparisons.

This analysis does not quantify observational uncertainty or establish a cause. So, the regional sensitivity check is not a confidence interval. But a useful next steps is running a comparison with independent coastal measurements and daily temperatures.

## Sources and Assistance

Temperature data: NOAA OISST v2.1 monthly means through NOAA PSL and ERDDAP. The maps use latitude and longitude directly, without a coastline layer.

See `data/README.md` for data-access instructions and `docs/references.md` for source URLs and scientific references.

Code, calculations, tests, and draft materials were prepared with assistance from ChatGPT (Codex).
