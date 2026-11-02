"""Run the complete regional SST analysis and recreate figures and tables.

Usage from the project root: python scripts/run_analysis.py
"""
from __future__ import annotations

import calendar
import json
from pathlib import Path
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.patches import Polygon
from matplotlib.ticker import FuncFormatter
import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.analysis_tools import (subset_region, validate_monthly_sst, fixed_ocean_mask,
    area_weighted_mean, annual_mean, monthly_anomalies, linear_trend, decade_difference)
from scripts.download_data import download

INK = "#14344B"
TEAL = "#087E8B"
CORAL = "#D8683B"
PALE = "#EEF4F6"
MONTHS = [calendar.month_abbr[i] for i in range(1, 13)]


def configure_style():
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12,
        "axes.titlesize": 17, "axes.labelsize": 12, "axes.titleweight": "bold",
        "axes.titlecolor": INK, "text.color": INK, "axes.labelcolor": INK,
        "axes.spines.top": False, "axes.spines.right": False,
        "axes.edgecolor": "#B0BEC5", "xtick.color": INK, "ytick.color": INK,
        "grid.color": "#DCE5E9", "grid.linewidth": .7, "savefig.facecolor": "white"})


def save_figure(fig, stem):
    for suffix in ("png", "pdf"):
        destination = ROOT / "figures" / f"{stem}.{suffix}"
        temporary = destination.with_name("." + destination.name + ".tmp")
        fig.savefig(temporary, format=suffix, dpi=220, bbox_inches="tight")
        temporary.replace(destination)
    plt.close(fig)


def draw_coast(ax, bounds=(-162, -153, 18, 23), label_islands=True):
    """Draw public-domain Natural Earth coastline polygons without cartopy."""
    west, east, south, north = bounds
    coastline = json.loads((ROOT / "data/raw/ne_50m_land.geojson").read_text())
    for feature in coastline["features"]:
        geometry = feature["geometry"]
        polygons = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        for polygon in polygons:
            ring = np.asarray(polygon[0])
            if ring[:, 0].max() < west or ring[:, 0].min() > east or ring[:, 1].max() < south or ring[:, 1].min() > north:
                continue
            ax.add_patch(Polygon(ring, facecolor="#F2EFE7", edgecolor=INK, linewidth=.65, zorder=5))
    ax.set_xlim(west, east)
    ax.set_ylim(south, north)
    ax.set_aspect(1 / np.cos(np.deg2rad((south + north) / 2)))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, pos: f"{abs(value):.0f}°W"))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda value, pos: f"{value:.0f}°N"))
    ax.set_xlabel("Longitude")
    ax.set_ylabel("Latitude")
    if label_islands:
        for label, lon, lat, dx, dy in [("Kauaʻi", -159.5, 22.05, -0.7, .35),
                                        ("Oʻahu", -157.95, 21.5, -.45, -.65),
                                        ("Maui", -156.35, 20.8, .2, .55),
                                        ("Hawaiʻi", -155.5, 19.6, .4, -.6)]:
            ax.annotate(label, (lon, lat), xytext=(lon + dx, lat + dy), fontsize=10,
                zorder=6, ha="center", arrowprops={"arrowstyle": "-", "color": INK, "lw": .65},
                bbox={"facecolor": "white", "alpha": .8, "edgecolor": "none", "pad": 1})


def run_analysis():
    """Load real data, calculate results, save machine-readable outputs and figures."""
    configure_style()
    for folder in ("data/processed", "figures", "outputs"):
        (ROOT / folder).mkdir(exist_ok=True, parents=True)
    raw_path = download()
    with xr.open_dataset(raw_path) as dataset:
        raw_sst = dataset.sst.load()
    sst = subset_region(raw_sst)
    checks = validate_monthly_sst(sst)
    expected = pd.date_range("1982-01-01", "2025-12-01", freq="MS")
    if not np.array_equal(sst.time.values, expected.values):
        raise AssertionError("Expected exactly 528 monthly observations from 1982-2025.")
    mask = fixed_ocean_mask(sst)
    sst = sst.where(mask)
    regional = area_weighted_mean(sst, mask)
    annual = annual_mean(regional)
    annual_grid = annual_mean(sst)
    monthly_anomaly = monthly_anomalies(regional)
    annual_baseline = float(annual.sel(year=slice(1991, 2020)).mean())
    annual_anomaly = annual - annual_baseline
    slope = float(linear_trend(annual))
    difference = float(decade_difference(annual))
    difference_grid = decade_difference(annual_grid)
    grid_trend = linear_trend(annual_grid)
    reference_grid = sst.sel(time=slice("1991", "2020")).groupby("time.month").mean("time")
    early_monthly = regional.sel(time=slice("1982", "1991")).groupby("time.month").mean("time")
    late_monthly = regional.sel(time=slice("2016", "2025")).groupby("time.month").mean("time")
    season_change = late_monthly - early_monthly

    # Independent checks compare the same science through separate calculations.
    first = sst.isel(time=0).values.astype("float64")
    weights = np.broadcast_to(np.cos(np.deg2rad(sst.latitude.values.astype("float64")))[:, None], first.shape)
    keep = mask.values
    independent_spatial = float(np.sum(first[keep] * weights[keep]) / np.sum(weights[keep]))
    np.testing.assert_allclose(regional.values[0], independent_spatial, rtol=1e-12)
    baseline_months = monthly_anomaly.sel(time=slice("1991", "2020")).groupby("time.month").mean("time")
    np.testing.assert_allclose(baseline_months, 0, atol=1e-10)
    independent_slope = float(np.polyfit(annual.year.values, annual.values, 1)[0] * 10)
    np.testing.assert_allclose(slope, independent_slope, atol=1e-10)
    np.testing.assert_allclose(area_weighted_mean(grid_trend, mask), slope, atol=1e-10)
    day_weighted_1982 = np.average(regional.sel(time="1982").values,
        weights=regional.sel(time="1982").time.dt.days_in_month.values)
    np.testing.assert_allclose(annual.sel(year=1982), day_weighted_1982, atol=1e-10)

    sensitivity = []
    for name, bounds in [("Main analysis", (18, 23, -162, -153)),
                         ("Smaller surrounding box", (19, 22, -160, -154)),
                         ("Larger surrounding box", (17, 24, -164, -151))]:
        region = subset_region(raw_sst, *bounds)
        region_mask = fixed_ocean_mask(region)
        years = annual_mean(area_weighted_mean(region, region_mask))
        sensitivity.append({"region": name, "south_deg_n": bounds[0], "north_deg_n": bounds[1],
            "west_deg_e": bounds[2], "east_deg_e": bounds[3],
            "complete_ocean_cells": int(region_mask.sum()),
            "trend_c_per_decade": float(linear_trend(years)),
            "late_minus_early_c": float(decade_difference(years))})
    pd.DataFrame(sensitivity).to_csv(ROOT / "data/processed/domain_sensitivity.csv", index=False)

    annual_table = pd.DataFrame({"year": annual.year.values,
        "sst_c": annual.values, "anomaly_c_1991_2020": annual_anomaly.values})
    annual_table.to_csv(ROOT / "data/processed/annual_regional_sst.csv", index=False)
    monthly_table = pd.DataFrame({"time": pd.DatetimeIndex(regional.time.values),
        "sst_c": regional.values, "anomaly_c_1991_2020": monthly_anomaly.values})
    monthly_table.to_csv(ROOT / "data/processed/monthly_regional_sst.csv", index=False)
    seasonal_table = pd.DataFrame({"month": np.arange(1, 13), "month_name": MONTHS,
        "early_sst_c_1982_1991": early_monthly.values,
        "late_sst_c_2016_2025": late_monthly.values,
        "late_minus_early_c": season_change.values})
    seasonal_table.to_csv(ROOT / "data/processed/seasonal_comparison.csv", index=False)
    output_ds = xr.Dataset({"sst": sst, "complete_ocean_mask": mask.astype("i1"),
        "annual_sst": annual_grid, "trend": grid_trend, "decade_difference": difference_grid,
        "monthly_reference_climatology": reference_grid})
    output_ds.attrs.update({"title": "Hawaiian Islands regional SST analysis",
        "data_source": "NOAA OISST v2.1 monthly means via NOAA PSL and ERDDAP",
        "study_period": "1982-2025", "baseline": "1991-2020",
        "region": "18-23N, 162-153W; bounds select grid-cell centers",
        "annual_aggregation": "monthly SST weighted by calendar days; then equal-weight annual means for decade comparisons"})
    output_ds.to_netcdf(ROOT / "data/processed/hawaii_sst_analysis.nc")

    max_year = int(annual.idxmax())
    min_year = int(annual.idxmin())
    complete_ocean = int(mask.sum())
    full_land = int(sst.isnull().all("time").sum())
    check_results = {"all_passed": True, "checks": [
        "Exactly 528 unique, consecutive monthly observations, January 1982 to December 2025",
        "Ordered, finite spatial coordinates and Celsius values inside source valid range",
        "Fixed ocean mask includes only cells valid in all 528 months",
        "Cosine-weighted mean matches independent NumPy calculation",
        "Each 1991-2020 calendar-month anomaly has a zero reference-period mean",
        "Trend matches independent numpy.polyfit result",
        "Regional trend equals the area-weighted mean of grid-cell trends",
        "1982 annual mean matches independent month-length-weighted calculation"]}
    summary = {"question": "How did sea surface temperatures around the main Hawaiian Islands change between 1982 and 2025?",
        "period": "1982-2025", "baseline": "1991-2020", "early_period": "1982-1991", "late_period": "2016-2025",
        "region": {"south_deg_n": 18, "north_deg_n": 23, "west_deg_e": -162, "east_deg_e": -153},
        "grid_spacing_degrees": .25, "complete_ocean_cells": complete_ocean,
        "excluded_cells": int(mask.size - complete_ocean), "source_checks": checks,
        "annual_baseline_sst_c": annual_baseline,
        "early_decade_sst_c": float(annual.sel(year=slice(1982, 1991)).mean()),
        "late_decade_sst_c": float(annual.sel(year=slice(2016, 2025)).mean()),
        "late_minus_early_c": difference, "trend_c_per_decade": slope,
        "fitted_change_1982_2025_c": slope * (2025 - 1982) / 10,
        "warmest_year": max_year, "warmest_year_sst_c": float(annual.sel(year=max_year)),
        "warmest_year_anomaly_c": float(annual_anomaly.sel(year=max_year)),
        "coolest_year": min_year, "coolest_year_sst_c": float(annual.sel(year=min_year)),
        "coolest_year_anomaly_c": float(annual_anomaly.sel(year=min_year)),
        "grid_difference_min_c": float(difference_grid.min()), "grid_difference_max_c": float(difference_grid.max()),
        "grid_cells_warmer_fraction": float((difference_grid.where(mask) > 0).where(mask).mean()),
        "largest_seasonal_increase_month": MONTHS[int(season_change.argmax("month"))],
        "largest_seasonal_increase_c": float(season_change.max()),
        "smallest_seasonal_increase_month": MONTHS[int(season_change.argmin("month"))],
        "smallest_seasonal_increase_c": float(season_change.min()),
        "all_months_warmer": bool((season_change > 0).all()),
        "domain_sensitivity": sensitivity,
        "interpretation": "Descriptive regional SST changes. No causal attribution or formal significance test.",
        "data_checks": check_results}
    (ROOT / "outputs/summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (ROOT / "outputs/data_checks.json").write_text(json.dumps(check_results, indent=2) + "\n")

    # Figure 1: all 44 years, centered on a declared historical baseline.
    fig, ax = plt.subplots(figsize=(10.4, 5.6), layout="constrained")
    years = annual.year.values
    anomalies = annual_anomaly.values
    ax.fill_between(years, 0, anomalies, where=anomalies >= 0, interpolate=True, color=CORAL, alpha=.2)
    ax.fill_between(years, 0, anomalies, where=anomalies <= 0, interpolate=True, color=TEAL, alpha=.2)
    ax.plot(years, anomalies, color=INK, lw=1.8, marker="o", ms=3.8, label="Annual regional SST")
    fitted = (slope / 10) * (years - years.mean()) + float(annual_anomaly.mean())
    ax.plot(years, fitted, color=CORAL, lw=2.2, ls="--", label=f"Linear trend: {slope:+.3f} °C/decade")
    ax.axhline(0, color="#718994", lw=.8)
    ax.grid(axis="y", zorder=0)
    ax.set(xlabel="Year", ylabel="Annual SST anomaly (°C)", xlim=(1981, 2026))
    ax.set_title("Ocean temperatures around Hawaiʻi, 1982–2025", loc="left", pad=32)
    ax.text(0, 1.03, "Area-weighted annual means relative to the 1991–2020 mean", transform=ax.transAxes,
        fontsize=11, color="#527184")
    ax.legend(loc="upper left", frameon=False, fontsize=10.5)
    ax.annotate(f"{max_year}: {float(annual_anomaly.sel(year=max_year)):+.2f} °C", (max_year, float(annual_anomaly.sel(year=max_year))),
        xytext=(-12, -32), textcoords="offset points", ha="right", fontsize=10,
        arrowprops={"arrowstyle": "-", "color": INK}, bbox={"facecolor":"white","edgecolor":"none","alpha":.8})
    save_figure(fig, "fig01_annual_temperature")

    # Figure 2: equal-size first and last decades, for each calendar month.
    fig, (ax, delta) = plt.subplots(2, 1, figsize=(10.4, 7), sharex=True,
        gridspec_kw={"height_ratios": [2, 1]}, layout="constrained")
    month_index = np.arange(1, 13)
    ax.plot(month_index, early_monthly, "o-", color=TEAL, lw=2.3, label="1982–1991")
    ax.plot(month_index, late_monthly, "o-", color=CORAL, lw=2.3, label="2016–2025")
    ax.set_title("Seasonal temperatures in the first and last decades", loc="left", pad=16)
    ax.set_ylabel("Monthly mean SST (°C)")
    ax.grid(axis="y")
    ax.legend(frameon=False, ncol=2, loc="upper left")
    delta.bar(month_index, season_change, color=CORAL, width=.65)
    delta.axhline(0, color=INK, lw=.8)
    delta.set_ylabel("Later − earlier (°C)")
    delta.set_xticks(month_index, MONTHS)
    delta.set_xlabel("Calendar month")
    delta.grid(axis="y")
    delta.set_axisbelow(True)
    delta.set_xlim(.4, 12.6)
    save_figure(fig, "fig02_seasonal_comparison")

    # Figure 3: no interpolation of the 0.25-degree source cells.
    fig, ax = plt.subplots(figsize=(10.4, 6.1), layout="constrained")
    bound = max(.2, np.ceil(float(np.abs(difference_grid).max()) * 10) / 10)
    mesh = ax.pcolormesh(sst.longitude, sst.latitude, difference_grid,
        cmap="RdBu_r", norm=TwoSlopeNorm(vmin=-bound, vcenter=0, vmax=bound), shading="nearest", rasterized=True)
    draw_coast(ax)
    ax.set_title("Geographic pattern of ocean temperature change", loc="left", pad=30)
    ax.text(0, 1.03, "2016–2025 mean minus 1982–1991 mean; 0.25° ocean grid", transform=ax.transAxes,
        fontsize=11, color="#527184")
    fig.colorbar(mesh, ax=ax, label="SST difference (°C)", shrink=.82, pad=.025)
    save_figure(fig, "fig03_spatial_change")

    # Figure 4: study area and baseline temperatures make the domain explicit.
    fig, ax = plt.subplots(figsize=(10.4, 6.1), layout="constrained")
    climate_grid = annual_grid.sel(year=slice(1991, 2020)).mean("year")
    mesh = ax.pcolormesh(sst.longitude, sst.latitude, climate_grid, cmap="YlGnBu_r",
        shading="nearest", rasterized=True)
    draw_coast(ax)
    ax.set_title("Study area around the main Hawaiian Islands", loc="left", pad=30)
    ax.text(0, 1.03, f"1991–2020 annual mean SST; {complete_ocean} ocean cells with complete coverage", transform=ax.transAxes,
        fontsize=11, color="#527184")
    fig.colorbar(mesh, ax=ax, label="Mean SST (°C)", shrink=.82, pad=.025)
    save_figure(fig, "fig04_study_area")

    captions = f"""# Scientific figure captions

**Figure 1. Annual regional sea surface temperature anomalies, 1982–2025.**
The regional mean covers ocean grid cells centered within 18–23°N and 162–153°W.
Cosine(latitude) weighting accounts for grid-cell area. Annual means weight monthly
temperatures by calendar days. Anomalies subtract the mean annual temperature for
1991–2020 ({annual_baseline:.3f} °C). The dashed line is a descriptive least-squares
fit of {slope:+.3f} °C per decade. It does not constitute causal attribution or a
formal significance test. Source: NOAA OISST v2.1 monthly means.

**Figure 2. Seasonal comparison between 1982–1991 and 2016–2025.**
The upper panel shows the mean regional SST for each calendar month in two equal
ten-year periods. The lower panel subtracts the earlier monthly climatology from
the later climatology. Spatial weights and the fixed ocean mask match Figure 1.
Source: NOAA OISST v2.1 monthly means.

**Figure 3. Spatial pattern of SST change.**
Colors show each ocean cell's 2016–2025 mean annual SST minus its 1982–1991 mean
annual SST. Annual means weight months by calendar days, and each year contributes
equally to its decade. The color scale centers on zero, and cells retain their
native 0.25° spacing. Source: NOAA OISST v2.1; coastline: Natural Earth, 1:50m.

**Figure 4. Study area and reference-period sea surface temperature.**
Colors show the mean of annual SST over 1991–2020. The rectangle is the declared
analysis region, rather than a nearshore reef monitoring boundary. Only the
{complete_ocean} ocean cells with complete 1982–2025 coverage enter the analysis.
Source: NOAA OISST v2.1; coastline: Natural Earth, 1:50m.
"""
    (ROOT / "figures/figure_captions.md").write_text(captions)
    print(json.dumps({key: summary[key] for key in ["complete_ocean_cells", "trend_c_per_decade",
        "late_minus_early_c", "warmest_year", "warmest_year_anomaly_c", "all_months_warmer"]}, indent=2))
    return summary


if __name__ == "__main__":
    run_analysis()
