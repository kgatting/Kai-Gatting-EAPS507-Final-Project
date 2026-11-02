"""Download a small NOAA OISST subset and public-domain coastline geometry."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import time
from urllib.parse import quote
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
DATASET = "noaa_psl_2d74_d418_a6fb"
BASE = f"https://comet.nefsc.noaa.gov/erddap/griddap/{DATASET}"
QUERY = "sst[(1982-01-01T00:00:00Z):1:(2025-12-01T00:00:00Z)][(17.125):1:(23.875)][(196.125):1:(208.875)]"
NETCDF_URL = BASE + ".nc?" + quote(QUERY, safe="(),:")
META_URL = f"https://comet.nefsc.noaa.gov/erddap/info/{DATASET}/index.json"
COAST_URL = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_land.geojson"


def fetch(url: str, destination: Path, refresh: bool = False) -> dict:
    """Retrieve one public file, atomically, and retain its SHA-256 checksum."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists() and not refresh:
        return {"url": url, "file": str(destination.relative_to(ROOT)),
                "sha256": hashlib.sha256(destination.read_bytes()).hexdigest(),
                "size_bytes": destination.stat().st_size, "used_cached_file": True}
    error = None
    for attempt in range(3):
        try:
            request = Request(url, headers={"User-Agent": "EAPS507-Hawaii-SST-educational-project/1.0"})
            with urlopen(request, timeout=90) as response:
                payload = response.read()
            if len(payload) < 100:
                raise ValueError("Server returned an unexpectedly small file.")
            temporary = destination.with_suffix(destination.suffix + ".part")
            temporary.write_bytes(payload)
            temporary.replace(destination)
            return {"url": url, "file": str(destination.relative_to(ROOT)),
                    "sha256": hashlib.sha256(payload).hexdigest(),
                    "size_bytes": len(payload), "retrieved_utc": datetime.now(timezone.utc).isoformat()}
        except Exception as exc:
            error = exc
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"Could not download {url}: {error}")


def download(refresh: bool = False) -> Path:
    """Return the raw NetCDF path, with source and retrieval metadata saved."""
    raw = ROOT / "data/raw"
    provenance_path = raw / "download_provenance.json"
    previous = json.loads(provenance_path.read_text()) if provenance_path.exists() else {}
    records = []
    for url, name in [(NETCDF_URL, "hawaii_oisst_monthly_1982_2025.nc"),
                      (META_URL, "oisst_metadata.json"),
                      (COAST_URL, "ne_50m_land.geojson")]:
        record = fetch(url, raw / name, refresh=refresh)
        if record.get("used_cached_file"):
            old = next((item for item in previous.get("files", []) if item["file"] == record["file"]), {})
            record["retrieved_utc"] = old.get("retrieved_utc", "preexisting local file; original retrieval time unavailable")
        records.append(record)
        print(f"Ready: {name} ({record['size_bytes']:,} bytes)", flush=True)
    provenance = {"dataset_id": DATASET, "version": "NOAA OISST v2.1 monthly means",
                  "query": QUERY, "raw_bounds": {"south": 17, "north": 24, "west": -164, "east": -151},
                  "analysis_bounds": {"south": 18, "north": 23, "west": -162, "east": -153},
                  "files": records}
    provenance_path.write_text(json.dumps(provenance, indent=2) + "\n")
    return raw / "hawaii_oisst_monthly_1982_2025.nc"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--refresh", action="store_true", help="Download again even if files already exist")
    args = parser.parse_args()
    download(args.refresh)
