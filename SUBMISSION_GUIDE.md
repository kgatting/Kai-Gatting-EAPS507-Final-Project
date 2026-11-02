# Submission guide

The analysis and written materials are complete locally. No GitHub publication,
Brightspace upload, or student voice recording has been performed.

## GitHub repository

1. Extract the project folder from the ZIP. Open a terminal inside that folder.
2. Review `README.md`, the notebook, figures, and script, and run the tests.
3. Create a new, empty GitHub repository named `hawaii-sst-project`. Leave the
   GitHub "Add a README" option unchecked because this project already has one.
4. Copy the new repository's HTTPS or SSH address and run:

```bash
git remote add origin YOUR_REPOSITORY_ADDRESS
git push -u origin main
```

Replace the uppercase text with the actual repository address. The ZIP includes
the local `.git` history. If your unzip software hides it, enable hidden items.
Authentication is handled through your own GitHub account. Do not paste passwords
or access tokens into project files.

Open the published repository in a browser and confirm that the notebook,
module, tests, figures, README, and environment files appear. Raw files stay
untracked and can be downloaded with the supplied script. Share the real URL
with your instructor. There is no placeholder repository URL in the analysis.

## Recorded presentation

Open `presentation/Hawaii_SST_Presentation.pptx`. Its speaker notes contain the
same wording as `presentation/Hawaii_SST_Speaking_Script.pdf`. Rehearse at a
comfortable pace near 140 words per minute and aim for 8-10 minutes. Use
PowerPoint Record, Zoom, or another screen recorder to record the slides with
your narration. The presentation file itself contains no recorded audio/video.

Explain the question, data, processing, figures, main findings, and limitations.
Use your own voice and make sure you can explain the area weighting, annual
averaging, and descriptive trend. Open the resulting recording and check the
duration, readability, and audible narration before uploading it to Brightspace.

## Included assignment components

- One-page proposal: `docs/Hawaii_SST_Project_Proposal.pdf`
- Progress checkpoint summary: `docs/progress_check.md`
- Executed notebook: `notebooks/final_analysis.ipynb`
- Reusable module: `src/analysis_tools.py`
- Eighteen code tests: `tests/test_analysis_tools.py`
- Four scientific figures and captions: `figures/`
- README and reproducible environment files: project root
- Report: `docs/Hawaii_SST_Final_Report.pdf`
- Presentation and timed speaking script: `presentation/`
- Full numerical results and validation logs: `data/processed/` and `outputs/`

The proposal and checkpoint files summarize the current project. They do not
claim that earlier proposal or checkpoint submissions occurred.
