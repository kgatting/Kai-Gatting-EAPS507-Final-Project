"""Write the reproducible analysis notebook from transparent cell definitions."""
from pathlib import Path
import json
import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]


def build():
    summary = json.loads((ROOT / "outputs/summary.json").read_text())
    captions = (ROOT / "figures/figure_captions.md").read_text().split("**Figure ")[1:]
    md, code = nbf.v4.new_markdown_cell, nbf.v4.new_code_cell
    cells = [
        md("""# Ocean temperature changes around the Hawaiian Islands, 1982-2025
**Kai Gatting | EAPS 50700 | Final project**

## Scientific question
How did sea surface temperatures around the main Hawaiian Islands change between
1982 and 2025? I am interested in the surrounding ocean because I grew up in
Hawaiʻi. A focused regional question also makes it possible to show the complete
data-processing workflow and examine its limitations.

This notebook uses **real NOAA OISST v2.1 monthly mean SST**. Its original dimensions
are time, latitude, and longitude. The analysis uses Python/xarray subsetting,
grouping, vectorized calculations, reusable functions, and tests. All reported
findings below follow from the downloaded data.

**Reproduction:** Start a fresh kernel and run every cell from top to bottom.
The ZIP includes the small raw snapshot, and the loader downloads it if absent.
No API key is needed. Install the packages in `requirements.txt` first."""),
        code("""from pathlib import Path
import sys, json, subprocess, calendar
import numpy as np
import pandas as pd
import xarray as xr
from IPython.display import display, Image, Markdown

# Find the project using relative structure, whether launched from root or notebooks/.
ROOT = next((p for p in [Path.cwd(), *Path.cwd().parents]
             if (p / 'src/analysis_tools.py').exists()), None)
if ROOT is None:
    raise RuntimeError('Open this notebook from inside the extracted project folder.')
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from scripts.download_data import download
from src.analysis_tools import (subset_region, validate_monthly_sst, fixed_ocean_mask,
    area_weighted_mean, annual_mean, monthly_anomalies, linear_trend, decade_difference)
print('Python', sys.version.split()[0], '| xarray', xr.__version__)"""),
        md("""## 1. Data source, variables, and coverage
NOAA combines satellite and in situ measurements into its OISST product and
interpolates gaps on a regular grid. The monthly field comes from NOAA PSL and
is distributed through NOAA ERDDAP. See [NOAA's product description](https://www.ncei.noaa.gov/products/optimum-interpolation-sst)
and [the monthly dataset metadata](https://comet.nefsc.noaa.gov/erddap/info/noaa_psl_2d74_d418_a6fb/index.html).

The variable is `sst`, measured in **degrees Celsius**, at **0.25°** spacing.
The downloaded envelope covers 17-24°N and 164-151°W. The main analysis selects
18-23°N and 162-153°W, January 1982 through December 2025. We use 1991-2020 as
the reference period. The first and last decades are 1982-1991 and 2016-2025.
Both comparisons have ten years. NetCDF missing-value metadata are decoded by
xarray. Exact source requests and SHA-256 checksums are retained."""),
        code("""raw_path = download()
with xr.open_dataset(raw_path) as source:
    raw = source.load()
display(raw)
display(pd.Series({
    'units': raw.sst.attrs.get('units'),
    'first_month': str(raw.time.values[0])[:10],
    'last_month': str(raw.time.values[-1])[:10],
    'latitude_spacing_degrees': float(raw.latitude.diff('latitude').mean()),
    'longitude_spacing_degrees': float(raw.longitude.diff('longitude').mean()),
    'raw_min_sst_c': float(raw.sst.min()),
    'raw_max_sst_c': float(raw.sst.max()),
    'raw_missing_fraction': float(raw.sst.isnull().mean())
}, name='Source inspection'))"""),
        md("""## 2. Subset, inspect, and retain a fixed ocean area
`subset_region()` normalizes longitude from 0-360° to -180..180° and selects
the analysis rectangle. The independent source mask identifies missing cells.
Only cells valid in **every month** enter the regional mean. This keeps the
area constant across the record. This project does not fill any missing SST.

The source's 20 × 36 rectangle has 720 cells. Of these, 708 ocean cells have
complete coverage and 12 are missing throughout the record. The valid values
range from about 21.55°C to 29.38°C. These are monthly grid-cell values, not
daily temperature extremes."""),
        code("""sst = subset_region(raw.sst, south=18, north=23, west=-162, east=-153)
inspection = validate_monthly_sst(sst)
mask = fixed_ocean_mask(sst)
sst = sst.where(mask)
display(pd.Series(inspection, name='Main region checks'))
print('Complete ocean cells:', int(mask.sum()), 'of', mask.size)
assert np.array_equal(sst.time.values,
    pd.date_range('1982-01-01', '2025-12-01', freq='MS').values)
assert int(mask.sum()) > 0
assert bool(sst.where(mask).notnull().sum(('latitude', 'longitude')).min() == mask.sum())"""),
        md(r"""## 3. Regional averages, anomalies, and descriptive change
For a regular latitude/longitude grid, the relative cell area is
$w_i = \cos(\phi_i)$. The monthly regional mean is

$$\overline{T}_m = \frac{\sum_{i\in O}w_iT_{m,i}}{\sum_{i\in O}w_i},$$

where $O$ is the fixed complete-ocean mask. Source float32 storage is converted
to float64 for weighted accumulation. The annual mean weights monthly means
by the number of calendar days in each month, including leap years.

Annual anomalies subtract the mean annual SST for 1991-2020. Monthly anomalies
subtract the corresponding calendar month's 1991-2020 mean. The descriptive
least-squares slope uses all 44 annual values. **No formal significance test
is performed**, and no p-value or causal attribution is claimed. The first/last
decade difference compares equal-weighted annual means in two ten-year periods."""),
        code("""regional = area_weighted_mean(sst, mask)
annual = annual_mean(regional)
monthly_anomaly = monthly_anomalies(regional, start=1991, end=2020)
baseline = float(annual.sel(year=slice(1991, 2020)).mean())
annual_anomaly = annual - baseline
trend = float(linear_trend(annual))
late_minus_early = float(decade_difference(annual))
annual_grid = annual_mean(sst)
spatial_difference = decade_difference(annual_grid)
display(pd.Series({
    'reference_annual_sst_c': baseline,
    'trend_c_per_decade': trend,
    'fitted_change_over_43_years_c': trend * 4.3,
    'early_decade_mean_sst_c': float(annual.sel(year=slice(1982, 1991)).mean()),
    'late_decade_mean_sst_c': float(annual.sel(year=slice(2016, 2025)).mean()),
    'late_minus_early_c': late_minus_early
}, name='Calculated results'))"""),
        md("""## 4. Independent calculation checks
These checks use independent NumPy calculations and known relationships rather
than accepting the module's output without comparison. They verify the spatial
weights, month-length weights, reference-period anomalies, fitted slope, and
equivalence between regional and spatially averaged grid-cell trends."""),
        code("""first = sst.isel(time=0).values.astype('float64')
weights = np.broadcast_to(np.cos(np.deg2rad(sst.latitude.values.astype('float64')))[:, None], first.shape)
independent_mean = np.sum(first[mask.values] * weights[mask.values]) / np.sum(weights[mask.values])
np.testing.assert_allclose(regional[0], independent_mean, rtol=1e-12)
np.testing.assert_allclose(monthly_anomaly.sel(time=slice('1991', '2020')).groupby('time.month').mean(), 0, atol=1e-10)
np.testing.assert_allclose(trend, np.polyfit(annual.year, annual.values, 1)[0] * 10, atol=1e-10)
np.testing.assert_allclose(trend, area_weighted_mean(linear_trend(annual_grid), mask), atol=1e-10)
np.testing.assert_allclose(annual.sel(year=1982), np.average(regional.sel(time='1982'),
    weights=regional.sel(time='1982').time.dt.days_in_month), atol=1e-10)
print('All independent calculation checks passed.')"""),
        md("""## 5. Recreate figures and machine-readable results
The shared pipeline uses the same imported calculation functions and creates
all figures, CSV tables, the gridded NetCDF, and the JSON summary. Running it
here ensures a fresh execution produces every analysis output. The next cells
display those outputs and interpret the actual results."""),
        code("""from scripts.run_analysis import run_analysis
summary = run_analysis()
np.testing.assert_allclose(summary['trend_c_per_decade'], trend, atol=1e-10)
np.testing.assert_allclose(summary['late_minus_early_c'], late_minus_early, atol=1e-10)
display(pd.read_csv(ROOT / 'data/processed/annual_regional_sst.csv').head())"""),
        code("display(Image(filename=str(ROOT / 'figures/fig01_annual_temperature.png')))"),
        md("**Figure " + captions[0].strip() + f"\n\n**Interpretation.** The full-period trend is **+{summary['trend_c_per_decade']:.3f}°C per decade**. "
           f"The fitted line rises {summary['fitted_change_1982_2025_c']:.3f}°C between 1982 and 2025. "
           f"The warmest annual regional average occurs in {summary['warmest_year']}, at {summary['warmest_year_sst_c']:.3f}°C "
           f"({summary['warmest_year_anomaly_c']:+.3f}°C relative to 1991-2020). The series also shows substantial year-to-year "
           "variability. The fitted change is distinct from the difference between the observed first and last years."),
        code("display(Image(filename=str(ROOT / 'figures/fig02_seasonal_comparison.png')))\ndisplay(pd.read_csv(ROOT / 'data/processed/seasonal_comparison.csv'))"),
        md("**Figure " + captions[1].strip() + f"\n\n**Interpretation.** Every calendar month is warmer in the later decade. "
           f"Monthly changes range from +{summary['smallest_seasonal_increase_c']:.3f}°C in March to "
           f"+{summary['largest_seasonal_increase_c']:.3f}°C in April. These are differences between monthly climatologies, "
           "rather than an estimate of daily heat-event frequency. The seasonal cycle remains visible in both periods."),
        code("display(Image(filename=str(ROOT / 'figures/fig03_spatial_change.png')))"),
        md("**Figure " + captions[2].strip() + f"\n\n**Interpretation.** All {summary['complete_ocean_cells']} analyzed ocean cells "
           f"are warmer in 2016-2025 than in 1982-1991. Cell differences range from +{summary['grid_difference_min_c']:.3f}°C "
           f"to +{summary['grid_difference_max_c']:.3f}°C. In this rectangle the increase is generally larger toward the north "
           "and smaller toward the southeast. The map establishes the geographical pattern within this dataset and period."),
        code("display(Image(filename=str(ROOT / 'figures/fig04_study_area.png')))"),
        md("**Figure " + captions[3].strip()),
        md("""## 6. Sensitivity to the chosen rectangle
The main box is one reasonable regional definition, rather than a unique
definition of waters around Hawaiʻi. The pipeline repeats the same calculations
for a smaller box and a larger surrounding box. Agreement helps assess whether
the main descriptive conclusion depends strongly on this particular rectangle.
It does **not** supply a confidence interval or measure observation errors."""),
        code("""sensitivity = pd.read_csv(ROOT / 'data/processed/domain_sensitivity.csv')
display(sensitivity)
print('Trend range across boxes:', sensitivity.trend_c_per_decade.min(),
      'to', sensitivity.trend_c_per_decade.max(), 'degrees C per decade')"""),
        md("""## 7. Reusable functions and tests
The imported module contains eight scientific functions with parameters,
return values, error handling, and docstrings. Eighteen tests check normal
inputs, expected failures, and vectorized behavior. The suite includes a
known cosine-weighted average, February in a leap year, incomplete years,
missing cells, an exact linear slope, monthly climatologies, and float32
accumulation. These are software tests, not statistical significance tests."""),
        code("""completed = subprocess.run([sys.executable, '-m', 'pytest', '-q'], cwd=ROOT,
    capture_output=True, text=True, check=True)
print(completed.stdout)
if completed.stderr:
    print(completed.stderr)
display(json.loads((ROOT / 'outputs/data_checks.json').read_text()))"""),
        md(f"""## 8. Answer, limitations, and next step
The regional monthly SST record supports a clear descriptive warming result.
The 2016-2025 mean was **{summary['late_decade_sst_c']:.3f}°C**, compared with
**{summary['early_decade_sst_c']:.3f}°C** in 1982-1991, a difference of
**+{summary['late_minus_early_c']:.3f}°C**. All calendar months and all analyzed
ocean cells were warmer in the later decade. The smaller and larger domains
also have positive trends near +0.177°C per decade.

The rectangle includes substantial open ocean. A 0.25° cell cannot resolve
individual bays, reefs, or shorelines. Monthly data conceal shorter heat events.
OISST combines measurements, interpolates gaps, and includes bias adjustments.
Changes in observations and processing, including version 2.1 improvements from
2016 onward, can affect consistency. This analysis does not quantify those
measurement uncertainties. Natural climate variability influences individual
years and decade comparisons, and the descriptive fit does not separate those
influences or establish the cause of warming. No causal attribution or formal
statistical significance claim follows from this analysis.

A useful next step is to compare this regional signal with independent coastal
measurements and daily SST. That would help assess nearshore agreement and the
duration of unusually warm events without expanding the present question.

## References and reproducibility
Sources and data-access details are in `docs/references.md` and `data/README.md`.
The project retains source requests, checksums, package versions, and meaningful
local Git commits. See the root README for setup and execution order. No passwords,
API keys, or machine-specific paths are required. Code and draft materials were
prepared with assistance from ChatGPT (Codex). Review and understand them before
submission.

""" + (ROOT / "docs/references.md").read_text().replace("# References", "### Source list", 1))
    ]
    nb = nbf.v4.new_notebook(cells=cells)
    nb.metadata = {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
                   "language_info": {"name": "python", "version": "3.12"}}
    path = ROOT / "notebooks/final_analysis.ipynb"
    nbf.write(nb, path)
    print(f"Wrote {len(cells)} cells to {path.name}")
    return path


if __name__ == "__main__":
    build()
