# NOAA Regional Surface Sea Temperautre (SST) Input

The included `hawaii_oisst_monthly_1982_2025.nc` file is the original approximately 3 MB regional NOAA OISST v2.1 monthly snapshot. It contains real sea surface temperatures, not simulated data.

- Variable: `sst`, in degrees Celsius.
- Original dimensions: time, latitude, longitude.
- Grid spacing: 0.25°.
- Period: January 1982 through December 2025, 528 monthly fields.
- Downloaded envelope: grid-cell centers within 17–24°N and 164–151°W.
- Main analysis: 18–23°N and 162–153°W.
- Source retrieval: November 2, 2026, as recorded in the original download record.
- File size: 3,086,416 bytes.
- SHA-256: `bb84a887622f7e07e4f03e053f381b48dd3fa2148d5320a4119fc6a64a32cfe2`.

The notebook reads this local NetCDF3 file with xarray's SciPy engine. Keeping the snapshot with the project avoids a network download during the analysis. The NetCDF file retains NOAA's source attributes. It has not been edited for this revision.

## Access the data from NOAA

Dataset metadata: https://comet.nefsc.noaa.gov/erddap/info/noaa_psl_2d74_d418_a6fb/index.html

The following original NOAA request downloads the same region and time range:

[Download the regional NetCDF from NOAA](https://comet.nefsc.noaa.gov/erddap/griddap/noaa_psl_2d74_d418_a6fb.nc?sst%5B(1982-01-01T00:00:00Z):1:(2025-12-01T00:00:00Z)%5D%5B(17.125):1:(23.875)%5D%5B(196.125):1:(208.875)%5D)

NOAA product description: https://www.ncei.noaa.gov/products/optimum-interpolation-sst

The original longitude coordinates use 0–360°. The notebook's region-selection function converts them to −180–180° and selects the main region. A fixed ocean mask retains only cells valid in all months. Missing source observations are not filled by this project.

## Processed results

`processed/` contains the calculated summary, annual and monthly regional temperatures, seasonal comparisons, and regional sensitivity results as CSV files. Running the notebook recreates these tables from the input data.
