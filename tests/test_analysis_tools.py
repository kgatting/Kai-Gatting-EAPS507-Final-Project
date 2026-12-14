"""Small, known-answer tests of scientific behavior, without downloading data."""
import numpy as np
import pandas as pd
import xarray as xr

from src.analysis_tools import (subset_region, validate_monthly_sst, fixed_ocean_mask,
    area_weighted_mean, annual_mean, monthly_anomalies, linear_trend, decade_difference)


def cube(periods=24, start="2000-01-01"):
    data = xr.DataArray(np.full((periods, 2, 2), 25.0),
        dims=("time", "latitude", "longitude"),
        coords={"time": pd.date_range(start, periods=periods, freq="MS"),
                "latitude": [0.0, 60.0], "longitude": [200.0, 201.0]},
        attrs={"units": "degree_C"})
    return data


def test_subset_normalizes_longitude_without_changing_input():
    original = cube()
    selected = subset_region(original, south=0, north=60, west=-161, east=-158)
    np.testing.assert_array_equal(selected.longitude, [-160, -159])
    np.testing.assert_array_equal(original.longitude, [200, 201])


def test_subset_rejects_empty_box():
    np.testing.assert_raises(ValueError, subset_region, cube(),
                             south=18, north=23, west=-162, east=-153)


def test_validation_normal_and_missing_land():
    data = cube()
    data[:, 0, 0] = np.nan
    checks = validate_monthly_sst(data)
    assert checks["months"] == 24
    assert np.isclose(checks["missing_fraction"], 0.25)


def test_validation_rejects_missing_month():
    np.testing.assert_raises(ValueError, validate_monthly_sst,
                             cube().isel(time=[0, 2, 3]))


def test_validation_rejects_wrong_units_and_range():
    data = cube()
    data.attrs["units"] = "K"
    np.testing.assert_raises(ValueError, validate_monthly_sst, data)
    data.attrs["units"] = "degree_C"
    data[0, 0, 0] = 100
    np.testing.assert_raises(ValueError, validate_monthly_sst, data)


def test_area_weights_known_answer():
    data = cube()
    data[:, 0, :] = 10
    data[:, 1, :] = 20
    # Equatorial cells have twice the area of cells at 60 degrees latitude.
    np.testing.assert_allclose(area_weighted_mean(data), 40 / 3)


def test_fixed_mask_excludes_a_cell_missing_once():
    data = cube()
    data[0, 0, 0] = np.nan
    mask = fixed_ocean_mask(data)
    assert int(mask.sum()) == 3
    np.testing.assert_allclose(area_weighted_mean(data, mask), 25)


def test_float32_source_accumulates_in_float64():
    data = cube().astype("float32").assign_coords(latitude=np.array([0, 60], dtype="float32"))
    data[:, 0, :] = 10
    data[:, 1, :] = 20
    result = area_weighted_mean(data)
    assert result.dtype == np.dtype("float64")
    np.testing.assert_allclose(result, 40 / 3, rtol=1e-12)


def test_area_weights_reject_misaligned_mask():
    data = cube()
    mask = fixed_ocean_mask(data).assign_coords(longitude=[202, 203])
    np.testing.assert_raises(ValueError, area_weighted_mean, data, mask)


def test_annual_mean_uses_leap_year_month_lengths():
    data = cube(12)
    data[:, :, :] = 0
    data[1, :, :] = 1  # February 2000 has 29 days out of 366.
    np.testing.assert_allclose(annual_mean(data), 29 / 366)


def test_annual_mean_rejects_partial_year():
    np.testing.assert_raises(ValueError, annual_mean, cube(11))


def test_annual_mean_preserves_missing_month_in_vectorized_input():
    data = cube(12)
    data[0, 0, 0] = np.nan
    result = annual_mean(data)
    assert np.isnan(result[0, 0, 0])
    assert result[0, 1, 1] == 25


def test_anomalies_vectorized_known_calendar_cycle():
    data = cube(36)
    seasonal = data.time.dt.month.values.astype(float)
    data[:] = seasonal[:, None, None]
    data[24:] = data[24:] + 2
    result = monthly_anomalies(data, start=2000, end=2001)
    np.testing.assert_allclose(result[:24], 0)
    np.testing.assert_allclose(result[24:], 2)


def test_anomalies_reject_incomplete_reference_period():
    np.testing.assert_raises(ValueError, monthly_anomalies, cube(12), 2000, 2001)


def test_linear_trend_vectorized_known_slopes():
    years = np.arange(2000, 2005)
    data = xr.DataArray(np.column_stack([years * 0.02, years * -0.05]),
        dims=("year", "cell"), coords={"year": years})
    np.testing.assert_allclose(linear_trend(data), [0.2, -0.5], atol=1e-12)


def test_linear_trend_missing_cell_is_not_silently_fitted():
    data = xr.DataArray([[1., 1.], [2., np.nan], [3., 3.]], dims=("year", "cell"),
                        coords={"year": [2000, 2001, 2002]})
    result = linear_trend(data)
    assert result[0] == 10
    assert np.isnan(result[1])


def test_linear_trend_rejects_too_few_years():
    data = xr.DataArray([1., 2.], dims="year", coords={"year": [2000, 2001]})
    np.testing.assert_raises(ValueError, linear_trend, data)


def test_decade_difference_known_answer_and_missing_year():
    years = np.arange(1982, 2026)
    data = xr.DataArray(years * .01, dims="year", coords={"year": years})
    assert np.isclose(float(decade_difference(data)), .34)
    np.testing.assert_raises(ValueError, decade_difference,
                             data.sel(year=slice(1983, 2025)))


def run_tests():
    """Run the 18 checks and stop if any result is wrong."""
    # NumPy checks raise AssertionError when a comparison fails.
    checks = [
        test_subset_normalizes_longitude_without_changing_input,
        test_subset_rejects_empty_box,
        test_validation_normal_and_missing_land,
        test_validation_rejects_missing_month,
        test_validation_rejects_wrong_units_and_range,
        test_area_weights_known_answer,
        test_fixed_mask_excludes_a_cell_missing_once,
        test_float32_source_accumulates_in_float64,
        test_area_weights_reject_misaligned_mask,
        test_annual_mean_uses_leap_year_month_lengths,
        test_annual_mean_rejects_partial_year,
        test_annual_mean_preserves_missing_month_in_vectorized_input,
        test_anomalies_vectorized_known_calendar_cycle,
        test_anomalies_reject_incomplete_reference_period,
        test_linear_trend_vectorized_known_slopes,
        test_linear_trend_missing_cell_is_not_silently_fitted,
        test_linear_trend_rejects_too_few_years,
        test_decade_difference_known_answer_and_missing_year,
    ]
    for check in checks:
        check()
    print(f"{len(checks)} tests passed.")
    return len(checks)
