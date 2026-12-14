# References

Huang, B., Liu, C., Banzon, V., Freeman, E., Graham, G., Hankins, B., Smith, T., &
Zhang, H.-M. (2021). Improvements of the Daily Optimum Interpolation Sea Surface
Temperature (DOISST) version 2.1. *Journal of Climate, 34*, 2923-2939.
https://doi.org/10.1175/JCLI-D-20-0166.1

NOAA National Centers for Environmental Information. (n.d.). *Optimum Interpolation
Sea Surface Temperature (OISST).* https://www.ncei.noaa.gov/products/optimum-interpolation-sst

NOAA Physical Sciences Laboratory. (n.d.). *NOAA OISST v2.1 monthly mean sea surface
temperature* [Data set, distributed by NOAA ERDDAP]. Retrieved November 2, 2026,
from https://comet.nefsc.noaa.gov/erddap/info/noaa_psl_2d74_d418_a6fb/index.html

## Code documentation

- [Python: Modules and packages](https://docs.python.org/3.13/tutorial/modules.html). Explains importing functions from separate Python files and organizing package folders

- [Python: pathlib.Path.mkdir](https://docs.python.org/3.13/library/pathlib.html#pathlib.Path.mkdir). Explains creating the folders used to save figures and processed results

- [Xarray: Opening datasets](https://docs.xarray.dev/en/stable/generated/xarray.open_dataset.html). Documents reading the NetCDF input with `xr.open_dataset` and selecting a file-reading engine

- [Xarray: Indexing and selecting data](https://docs.xarray.dev/en/stable/user-guide/indexing.html). Explains selecting geographic regions and time periods with `.sel()` and `slice()`

- [Xarray: Conditional masking with where](https://docs.xarray.dev/en/stable/generated/xarray.DataArray.where.html). Documents retaining values that meet a condition and masking excluded cells

- [Xarray: Area-weighted temperature](https://docs.xarray.dev/en/stable/examples/area_weighted_temperature.html). Explains cosine(latitude) weights and calculating weighted regional temperature averages

- [Xarray: GroupBy operations](https://docs.xarray.dev/en/stable/user-guide/groupby.html). Explains grouping observations by year or calendar month and calculating group averages

- [Xarray: Averages from monthly means](https://docs.xarray.dev/en/stable/examples/monthly-means.html). Explains using `days_in_month` to account for different month lengths when averaging monthly data

- [Xarray: Plotting](https://docs.xarray.dev/en/stable/user-guide/plotting.html). Explains plotting DataArrays, including two-dimensional fields and color scales

- [NumPy: polyfit](https://numpy.org/doc/stable/reference/generated/numpy.polyfit.html). Documents the least-squares line fit used as an independent check of the calculated temperature trend

- [NumPy: assert_allclose](https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_allclose.html). Explains comparing calculated and expected numerical results within a specified tolerance

- [NumPy: assert_raises](https://numpy.org/doc/stable/reference/generated/numpy.testing.assert_raises.html). Explains checking that invalid inputs produce the expected exception

- [pandas: date_range](https://pandas.pydata.org/docs/reference/api/pandas.date_range.html). Documents generating the expected monthly dates used to check the record's completeness

- [pandas: DataFrame.to_csv](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.to_csv.html). Documents exporting the calculated result tables as CSV files

- [Matplotlib: Quick start guide](https://matplotlib.org/stable/users/explain/quick_start.html). Explains figures, axes, subplots, plotting, labels, and legends

- [Matplotlib: Figure.savefig](https://matplotlib.org/stable/api/_as_gen/matplotlib.figure.Figure.savefig.html). Documents saving figures, including PNG and PDF outputs
