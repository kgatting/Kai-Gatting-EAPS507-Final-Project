# Progress checkpoint summary

Prepared November 2, 2026, with the completed local analysis. This document
does not represent an earlier submission or backdate any work.

- **Repository:** Local `hawaii-sst-project` Git repository. No remote GitHub URL
  has been created or submitted. See `SUBMISSION_GUIDE.md` to publish it.
- **Working loader:** `scripts/download_data.py` retrieves the NOAA regional
  monthly NetCDF file and records its checksum and source metadata.
- **Function and test:** `area_weighted_mean()` in `src/analysis_tools.py`
  passes the known-answer latitude-weighting test. Eighteen tests pass overall.
- **Figure:** `figures/fig01_annual_temperature.png` shows the full annual record.
- **Progress:** All 528 monthly fields are loaded and checked. The main result
  is +0.178 degrees C per decade, with a +0.660 degrees C first/last decade
  difference. Four figures, an executed notebook, and presentation materials
  accompany the final project.
- **Problem resolved:** Source float32 storage introduced a small disagreement
  between independent weighted sums. Regional calculations now accumulate in
  float64, and the independent calculation agrees.
- **Remaining student actions:** Review the code/results, publish the repository,
  record the presentation, and submit the required links/video to Brightspace.
