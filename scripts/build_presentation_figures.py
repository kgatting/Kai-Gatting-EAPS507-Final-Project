"""Create large-label slide versions of the scientific figures from saved results."""
from pathlib import Path
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
import numpy as np
import pandas as pd
import xarray as xr

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts.run_analysis import draw_coast, INK, TEAL, CORAL


def main():
    target = ROOT / "presentation/figures"
    target.mkdir(exist_ok=True)
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 17,
        "axes.labelsize": 18, "xtick.labelsize": 16, "ytick.labelsize": 16,
        "legend.fontsize": 15, "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK, "ytick.color": INK,
        "grid.color": "#DCE5E9", "savefig.facecolor": "white"})
    summary = json.loads((ROOT / "outputs/summary.json").read_text())
    annual = pd.read_csv(ROOT / "data/processed/annual_regional_sst.csv")
    seasonal = pd.read_csv(ROOT / "data/processed/seasonal_comparison.csv")
    with xr.open_dataset(ROOT / "data/processed/hawaii_sst_analysis.nc") as source:
        data = source.load()
    save = lambda fig, name: fig.savefig(target / name, dpi=180, bbox_inches="tight")

    fig, ax = plt.subplots(figsize=(13.2, 5.15), layout="constrained")
    x, y = annual.year.to_numpy(), annual.anomaly_c_1991_2020.to_numpy()
    ax.fill_between(x, 0, y, where=y>=0, interpolate=True, color=CORAL, alpha=.18)
    ax.fill_between(x, 0, y, where=y<=0, interpolate=True, color=TEAL, alpha=.18)
    ax.plot(x, y, "o-", color=INK, ms=4, lw=2)
    fitted = summary['trend_c_per_decade']/10*(x-x.mean())+y.mean()
    ax.plot(x, fitted, color=CORAL, lw=2.5, ls="--", label=f"Trend: +{summary['trend_c_per_decade']:.3f}°C/decade")
    ax.axhline(0,color="#718994",lw=.8)
    ax.grid(axis="y")
    ax.set(xlabel="Year",ylabel="Annual SST anomaly (°C)",xlim=(1981,2026))
    ax.legend(loc="upper left", frameon=False)
    save(fig,"fig01_annual_temperature.png")
    plt.close(fig)

    fig, (ax, delta) = plt.subplots(2,1,figsize=(13.2,5.8),sharex=True,
        gridspec_kw={"height_ratios":[2,1]},layout="constrained")
    ax.plot(seasonal.month, seasonal.early_sst_c_1982_1991, "o-",color=TEAL,lw=2.5,label="1982-1991")
    ax.plot(seasonal.month, seasonal.late_sst_c_2016_2025, "o-",color=CORAL,lw=2.5,label="2016-2025")
    ax.set_ylabel("Mean SST (°C)")
    ax.legend(frameon=False,ncol=2,loc="upper left")
    ax.grid(axis="y")
    delta.bar(seasonal.month,seasonal.late_minus_early_c,color=CORAL,width=.65)
    delta.set_xticks(seasonal.month,seasonal.month_name)
    delta.set_ylabel("Change (°C)")
    delta.set_yticks([0,.5,1.0])
    delta.set_ylim(0,1.05)
    delta.set_xlabel("Calendar month")
    delta.grid(axis="y")
    delta.set_axisbelow(True)
    save(fig,"fig02_seasonal_comparison.png")
    plt.close(fig)

    for name, field, cmap, label in [
        ("fig03_spatial_change.png",data.decade_difference,"RdBu_r","SST change (°C)"),
        ("fig04_study_area.png",data.annual_sst.sel(year=slice(1991,2020)).mean("year"),"YlGnBu_r","Mean SST (°C)")]:
        fig, ax=plt.subplots(figsize=(12.8,5.5),layout="constrained")
        options={}
        if name.startswith("fig03"):
            bound=np.ceil(float(np.abs(field).max())*10)/10
            options['norm']=TwoSlopeNorm(vmin=-bound,vcenter=0,vmax=bound)
        mesh=ax.pcolormesh(data.longitude,data.latitude,field,cmap=cmap,shading="nearest",**options)
        draw_coast(ax,label_islands=False)
        for text,lon,lat in [("Kauaʻi",-159.6,22.5),("Oʻahu",-158.0,21.0),("Maui",-156.2,21.45),("Hawaiʻi",-155.2,18.6)]:
            ax.text(lon,lat,text,ha="center",fontsize=13,color=INK,zorder=7,
                bbox={"facecolor":"white","alpha":.85,"edgecolor":"none","pad":1})
        fig.colorbar(mesh,ax=ax,label=label,shrink=.92,pad=.025)
        save(fig,name)
        plt.close(fig)
    print("Created four figures with larger labels for presentation slides.")


if __name__=="__main__":
    main()
