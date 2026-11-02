"""Testable xarray calculations for monthly sea surface temperatures.

All temperature differences are in degrees Celsius, and slopes are degrees
Celsius per decade. Functions do not download data or depend on local paths.
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import xarray as xr


def subset_region(sst: xr.DataArray, south: float = 18, north: float = 23,
                  west: float = -162, east: float = -153) -> xr.DataArray:
    """Normalize longitude to -180..180 and select a non-dateline rectangle.

    Parameters are grid-cell-center bounds in degrees north/east. An empty
    selection or invalid bounds raises ValueError. The source remains unchanged.
    """
    if not (-90 <= south < north <= 90 and -180 <= west < east <= 180):
        raise ValueError("Invalid geographic bounds or a dateline-crossing box.")
    for dim in ("time", "latitude", "longitude"):
        if dim not in sst.dims:
            raise ValueError(f"Missing dimension: {dim}")
    out = sst.assign_coords(longitude=((sst.longitude + 180) % 360) - 180)
    out = out.sortby("longitude").sortby("latitude")
    out = out.sel(latitude=slice(south, north), longitude=slice(west, east))
    if not out.sizes["latitude"] or not out.sizes["longitude"]:
        raise ValueError("No grid cells inside the requested region.")
    return out


def validate_monthly_sst(sst: xr.DataArray) -> dict:
    """Check dimensions, unique ordered months, coordinate order, and SST range.

    Missing land cells are allowed. Every month must have at least one valid
    observation and valid ocean temperatures must lie in [-3, 45] degrees C,
    the valid range specified by the source metadata.
    """
    if set(sst.dims) != {"time", "latitude", "longitude"}:
        raise ValueError("SST must have exactly time, latitude, longitude dimensions.")
    if any(size == 0 for size in sst.sizes.values()):
        raise ValueError("An SST dimension is empty.")
    units = sst.attrs.get("units", "")
    if units not in {"degree_C", "degrees_C", "degC", "degrees Celsius"}:
        raise ValueError(f"Expected Celsius input, found units={units!r}.")
    time = pd.DatetimeIndex(sst.time.values)
    if time.hasnans or time.has_duplicates or not time.is_monotonic_increasing:
        raise ValueError("Time must be valid, unique, and increasing.")
    months = time.to_period("M")
    expected = pd.period_range(months[0], months[-1], freq="M")
    if not months.equals(expected):
        raise ValueError("Monthly time coordinate has missing or duplicate months.")
    for dim in ("latitude", "longitude"):
        coords = sst[dim].values
        if not np.isfinite(coords).all() or not np.all(np.diff(coords) > 0):
            raise ValueError(f"{dim} must be finite and strictly increasing.")
    if not bool(sst.notnull().any(("latitude", "longitude")).all()):
        raise ValueError("At least one month has no valid ocean cells.")
    lo, hi = float(sst.min()), float(sst.max())
    if not np.isfinite([lo, hi]).all() or lo < -3 or hi > 45:
        raise ValueError("SST is outside the source's valid Celsius range [-3, 45].")
    return {"months": len(time), "first_month": str(months[0]),
            "last_month": str(months[-1]), "latitude_cells": sst.sizes["latitude"],
            "longitude_cells": sst.sizes["longitude"], "min_sst_c": lo,
            "max_sst_c": hi, "missing_fraction": float(sst.isnull().mean()),
            "valid_cells_min": int(sst.notnull().sum(("latitude", "longitude")).min()),
            "valid_cells_max": int(sst.notnull().sum(("latitude", "longitude")).max())}


def fixed_ocean_mask(sst: xr.DataArray) -> xr.DataArray:
    """Return cells with valid SST in every month, keeping area fixed in time."""
    mask = sst.notnull().all("time")
    if not bool(mask.any()):
        raise ValueError("No ocean cells have complete temporal coverage.")
    mask.name = "fixed_ocean_mask"
    return mask


def area_weighted_mean(sst: xr.DataArray, mask: xr.DataArray | None = None) -> xr.DataArray:
    """Average ocean SST with cosine(latitude) weights over a regular lat/lon grid.

    A supplied mask must have only latitude and longitude dimensions and align
    exactly with the input coordinates. Missing values are excluded.
    """
    for dim in ("latitude", "longitude"):
        if dim not in sst.dims:
            raise ValueError(f"Missing spatial dimension: {dim}")
    if mask is None:
        mask = fixed_ocean_mask(sst)
    if set(mask.dims) != {"latitude", "longitude"}:
        raise ValueError("Mask must have latitude and longitude dimensions only.")
    try:
        xr.align(sst, mask, join="exact")
    except ValueError as error:
        raise ValueError("Mask coordinates must match SST exactly.") from error
    if not bool(mask.any()):
        raise ValueError("Mask contains no ocean cells.")
    # The source stores float32 values and coordinates. Accumulate in float64
    # so summation order does not noticeably alter regional means.
    weights = np.cos(np.deg2rad(sst.latitude.astype("float64")))
    out = sst.astype("float64").where(mask).weighted(weights).mean(("latitude", "longitude"))
    out.name = "regional_sst"
    out.attrs = {"units": "degree_C", "long_name": "Area-weighted regional SST"}
    return out


def annual_mean(monthly: xr.DataArray) -> xr.DataArray:
    """Compute calendar-year means weighted by the number of days in each month.

    Each year must contain twelve unique months. If a cell has a missing month,
    its annual value is missing, rather than silently averaging eleven months.
    Works for both a regional time series and a full time/latitude/longitude cube.
    """
    if "time" not in monthly.dims or monthly.sizes["time"] == 0:
        raise ValueError("A nonempty time dimension is required.")
    time = pd.DatetimeIndex(monthly.time.values)
    if time.to_period("M").has_duplicates:
        raise ValueError("Duplicate monthly observations.")
    counts = monthly.time.groupby("time.year").count()
    if bool((counts != 12).any()):
        raise ValueError("Each annual mean requires twelve monthly observations.")
    days = monthly.time.dt.days_in_month.astype(float)
    numerator = (monthly * days).groupby("time.year").sum("time", skipna=False)
    denominator = days.groupby("time.year").sum("time")
    out = numerator / denominator
    out.attrs = dict(monthly.attrs)
    out.attrs["aggregation"] = "calendar-day-weighted monthly means"
    return out


def monthly_anomalies(sst: xr.DataArray, start: int = 1991, end: int = 2020) -> xr.DataArray:
    """Subtract the 1991-2020 climatology for the corresponding calendar month.

    All reference months must be present. The function supports vectorized
    regional time series or time/latitude/longitude data cubes.
    """
    if start > end or "time" not in sst.dims:
        raise ValueError("Invalid reference period or missing time dimension.")
    ref = sst.sel(time=slice(f"{start}-01-01", f"{end}-12-31"))
    periods = pd.DatetimeIndex(ref.time.values).to_period("M")
    expected = pd.period_range(f"{start}-01", f"{end}-12", freq="M")
    if not periods.equals(expected):
        raise ValueError("Reference period does not contain every required month.")
    climate = ref.groupby("time.month").mean("time", skipna=False)
    out = sst.groupby("time.month") - climate
    out.name = "sst_anomaly"
    out.attrs = {"units": "degree_C", "reference_period": f"{start}-{end}"}
    return out


def linear_trend(annual: xr.DataArray) -> xr.DataArray:
    """Return descriptive least-squares slopes in degrees C per decade.

    The year axis can accompany any number of spatial dimensions. Incomplete
    cells stay missing. This is a descriptive fit, not a significance test.
    """
    if "year" not in annual.dims or annual.sizes["year"] < 3:
        raise ValueError("Trend requires at least three annual observations.")
    years = annual.year.astype(float)
    if not np.isfinite(years).all() or not np.all(np.diff(years.values) > 0):
        raise ValueError("Years must be finite, unique, and increasing.")
    centered = years - years.mean("year")
    slope = (annual * centered).sum("year", skipna=False) / (centered ** 2).sum("year")
    out = slope * 10
    out.name = "sst_trend"
    out.attrs = {"units": "degree_C per decade", "method": "descriptive ordinary least squares"}
    return out


def decade_difference(annual: xr.DataArray, early=(1982, 1991), late=(2016, 2025)) -> xr.DataArray:
    """Subtract two equal-length, complete periods of annual means (late-early)."""
    if early[1] - early[0] != late[1] - late[0] or early[0] > early[1]:
        raise ValueError("Comparison periods must have equal positive lengths.")
    pieces = []
    for start, end in (early, late):
        selected = annual.sel(year=slice(start, end))
        if not np.array_equal(selected.year.values, np.arange(start, end + 1)):
            raise ValueError("A comparison period has missing years.")
        pieces.append(selected.mean("year", skipna=False))
    out = pieces[1] - pieces[0]
    out.name = "decade_sst_difference"
    out.attrs = {"units": "degree_C", "comparison": f"{late[0]}-{late[1]} minus {early[0]}-{early[1]}"}
    return out
