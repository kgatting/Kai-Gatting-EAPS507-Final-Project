# Data access and provenance

The analysis uses **real NOAA OISST v2.1 monthly mean sea surface temperature**,
not simulated values. NOAA PSL aggregates the daily OISST product to monthly
means. The NOAA ERDDAP service distributes that monthly gridded field.

- Dataset ID: `noaa_psl_2d74_d418_a6fb`
- Variable: `sst`, units `degree_C`
- Source grid: 0.25 degrees latitude by 0.25 degrees longitude
- Source dimensions: time, latitude, longitude
- Analysis period: January 1982 through December 2025 (528 months)
- Downloaded envelope: grid-cell centers inside 17-24 degrees N, 164-151 degrees W
- Main analysis: grid-cell centers inside 18-23 degrees N, 162-153 degrees W
- Baseline: 1991-2020
- First/last decades: 1982-1991 and 2016-2025

Run from the project root:

```bash
python scripts/download_data.py
```

The script requests only a small regional NetCDF file (about 3 MB), not the
global dataset. It also downloads source metadata and the Natural Earth 1:50m
land polygons used for map context. Files already present are reused. Use
`--refresh` only when deliberately fetching a new source snapshot. The exact
URLs, retrieval dates, byte counts, and SHA-256 checksums are in
`raw/download_provenance.json`. The provided archive includes the raw snapshot
for an offline rerun. Git ignores raw NetCDF/coastline files, so a fresh clone
downloads them through this script.

Raw files are read-only inputs to analysis. Missing values from the NetCDF
metadata are decoded by xarray. Twelve of the 720 cells in the main rectangle
are masked, and 708 have valid data in all 528 months. The fixed complete-ocean
mask prevents changing spatial coverage from changing the regional average.
No missing SST values are filled by this project. OISST itself interpolates
observations onto its grid, as described by NOAA.

`processed/` contains regional monthly/annual CSV tables, the monthly seasonal
comparison, a domain-sensitivity table, and a NetCDF file holding gridded results.
`../outputs/summary.json` and `data_checks.json` contain the numerical results
and assertions used by the report and presentation.

## Authoritative sources

NOAA product description:
https://www.ncei.noaa.gov/products/optimum-interpolation-sst

NOAA monthly data metadata and access:
https://comet.nefsc.noaa.gov/erddap/info/noaa_psl_2d74_d418_a6fb/index.html

Underlying monthly source field:
https://psl.noaa.gov/thredds/dodsC/Datasets/noaa.oisst.v2.highres/sst.mon.mean.nc

Natural Earth land polygons, public domain:
https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/

OISST is freely available with NOAA's stated limitations. Natural Earth data
are public domain. Cite the original data producers when reusing these files.
