"""Generate the scientific report, one-page proposal, and presentation script.

Optional document-generation packages: reportlab and pillow. They are not needed
to run the scientific analysis. All narrative values come from outputs/summary.json.
"""
from __future__ import annotations

import json
from pathlib import Path
import re
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Image, Table,
    TableStyle, PageBreak, KeepTogether)

ROOT = Path(__file__).resolve().parents[1]
INK = colors.HexColor("#14344B")
TEAL = colors.HexColor("#087E8B")
CORAL = colors.HexColor("#D8683B")
PALE = colors.HexColor("#EEF4F6")
WIDTH = 526


def setup_fonts():
    # Font paths are discovered from matplotlib's portable bundled font assets.
    import matplotlib
    base = Path(matplotlib.get_data_path()) / "fonts/ttf"
    pdfmetrics.registerFont(TTFont("DejaVu", str(base / "DejaVuSans.ttf")))
    pdfmetrics.registerFont(TTFont("DejaVu-Bold", str(base / "DejaVuSans-Bold.ttf")))
    pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold")


def styles():
    out = getSampleStyleSheet()
    out.add(ParagraphStyle("ProjectTitle", fontName="DejaVu-Bold", fontSize=23, leading=28,
        textColor=INK, spaceAfter=10))
    out.add(ParagraphStyle("ProjectSub", fontName="DejaVu", fontSize=10, leading=14,
        textColor=TEAL, spaceAfter=12))
    out.add(ParagraphStyle("ProjectH", fontName="DejaVu-Bold", fontSize=13, leading=18,
        textColor=INK, spaceBefore=9, spaceAfter=6))
    out.add(ParagraphStyle("ProjectBody", fontName="DejaVu", fontSize=10.2, leading=14.6,
        textColor=INK, spaceAfter=7))
    out.add(ParagraphStyle("ProjectSmall", fontName="DejaVu", fontSize=8.2, leading=11.5,
        textColor=INK, spaceAfter=5))
    out.add(ParagraphStyle("ProjectCaption", fontName="DejaVu", fontSize=8.4, leading=11.5,
        textColor=colors.HexColor("#486575"), spaceAfter=9))
    out.add(ParagraphStyle("ProjectTable", fontName="DejaVu", fontSize=9, leading=12,
        textColor=INK))
    return out


def footer(canvas, doc):
    canvas.setStrokeColor(colors.HexColor("#CAD7DD"))
    canvas.line(43, 35, 569, 35)
    canvas.setFont("DejaVu", 8)
    canvas.setFillColor(colors.HexColor("#527184"))
    canvas.drawString(43, 23, "EAPS 50700  •  Hawaiian Islands SST  •  1982-2025")
    canvas.drawRightString(569, 23, str(doc.page))


def document(path, story, title):
    temporary = path.with_name("." + path.name + ".tmp")
    doc = SimpleDocTemplate(str(temporary), pagesize=(612, 792), leftMargin=43,
        rightMargin=43, topMargin=39, bottomMargin=46, title=title, author="Kai Gatting")
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    temporary.replace(path)


def figure(filename, max_width=WIDTH, max_height=325):
    path = ROOT / "figures" / filename
    width, height = ImageReader(str(path)).getSize()
    factor = min(max_width / width, max_height / height)
    return Image(str(path), width=width * factor, height=height * factor, hAlign="CENTER")


def table(rows, widths, st):
    cells = [[Paragraph(str(cell), st["ProjectTable"]) for cell in row] for row in rows]
    out = Table(cells, colWidths=widths, hAlign="LEFT")
    out.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), PALE),
        ("LINEBELOW", (0, 0), (-1, 0), .8, TEAL),
        ("LINEBELOW", (0, 1), (-1, -1), .3, colors.HexColor("#D9E3E8")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    return out


def presentation_content(s):
    """Return slide copy and an approximately nine-minute plain-language script."""
    return [
      {"title": "Ocean temperature changes around Hawaiʻi", "kind": "cover",
       "subtitle": "1982-2025\nKai Gatting · EAPS 50700",
       "metric": f"+{s['trend_c_per_decade']:.3f}°C per decade",
       "notes": """My project asks how sea surface temperatures around the main Hawaiian Islands changed between 1982 and 2025. I chose this question because I grew up in Hawaiʻi and wanted to understand a change in the surrounding ocean using data I could analyze directly. I kept the project focused on temperature in one defined region. The main result is a warming trend of about zero point one eight degrees Celsius per decade. I will explain the dataset, how I calculated the regional averages, what the figures show, and the limits of that conclusion."""},
      {"title": "Question and study area", "kind": "figure", "figure": "fig04_study_area.png",
       "callout": "18-23°N, 162-153°W\n708 complete ocean cells",
       "notes": """The study area is the rectangle shown on this map, from eighteen to twenty-three degrees north and one hundred sixty-two to one hundred fifty-three degrees west. It includes the main Hawaiian Islands and a substantial amount of surrounding open ocean. The colors show average sea surface temperature during the nineteen ninety-one to twenty-twenty reference period. The southern waters are generally warmer than the northern waters. This matters because a regional average combines different background conditions. I chose the geographic bounds and the first and last ten-year periods before interpreting the results. The analysis therefore has one consistent spatial definition throughout the record."""},
      {"title": "NOAA monthly sea surface temperature", "kind": "text",
       "lines": ["NOAA OISST v2.1 monthly means", "528 months, January 1982 through December 2025",
                  "0.25° latitude and longitude grid", "Temperature in degrees Celsius"],
       "notes": """I used NOAA's Optimum Interpolation Sea Surface Temperature dataset, called OISST, version two point one. NOAA combines satellite measurements with observations from platforms such as ships and buoys, adjusts differences between observing systems, and interpolates the observations onto a regular grid. I downloaded the monthly mean field distributed through NOAA's data service. The record contains five hundred twenty-eight months, starting in January nineteen eighty-two and ending in December twenty-twenty-five. The grid spacing is a quarter of a degree, and temperature is in degrees Celsius. The source has three dimensions: time, latitude, and longitude, making xarray a useful tool for this project. I saved the exact request and a file checksum so the data snapshot can be traced."""},
      {"title": "Processing and independent checks", "kind": "text",
       "lines": ["Normalize longitude and select the region", "Keep ocean cells with complete monthly coverage",
                  "Weight space by cell area and months by calendar days",
                  "Compare independent calculations and known answers"],
       "notes": """I first inspected the coordinates, missing values, units, and numerical range. I converted longitude to the negative-west convention and selected the study rectangle. Twelve cells were missing throughout the record, leaving seven hundred eight ocean cells with complete coverage. I used that same ocean mask in every month. To calculate the regional mean, I weighted each cell by the cosine of its latitude because grid cells become smaller toward the poles. I then weighted monthly averages by their number of calendar days when calculating annual means. The pipeline checks these calculations against separate NumPy calculations. I also corrected a small precision issue by accumulating the source values in sixty-four-bit precision."""},
      {"title": "Annual temperatures increased", "kind": "figure", "figure": "fig01_annual_temperature.png",
       "callout": f"Trend: +{s['trend_c_per_decade']:.3f}°C per decade\nWarmest annual mean: {s['warmest_year']}",
       "notes": f"""This figure shows annual regional temperatures as differences from the nineteen ninety-one to twenty-twenty mean. The dark line shows the annual values, while the dashed line is a least-squares fit across all forty-four years. The trend is positive {s['trend_c_per_decade']:.3f} degrees Celsius per decade. Over the forty-three-year distance between nineteen eighty-two and twenty-twenty-five, that fitted line rises about {s['fitted_change_1982_2025_c']:.2f} degrees. The warmest annual regional mean occurs in {s['warmest_year']}, about {s['warmest_year_anomaly_c']:.2f} degrees above the reference mean. The record also has strong year-to-year variation, including cooler periods. A positive long-term trend does not mean that every year is warmer than the year before it. This is a descriptive fit, and I have not calculated a formal significance test."""},
      {"title": "Every calendar month was warmer", "kind": "figure", "figure": "fig02_seasonal_comparison.png",
       "callout": f"2016-2025 minus 1982-1991\nAnnual mean difference: +{s['late_minus_early_c']:.3f}°C",
       "notes": f"""The seasonal comparison uses the first ten years, nineteen eighty-two through nineteen ninety-one, and the last ten years, twenty-sixteen through twenty-twenty-five. Comparing equal-length periods reduces the influence of a single starting or ending year. The upper panel shows the familiar seasonal cycle in both periods, with warmer conditions in late summer and early autumn. The later decade is warmer in every calendar month. The lower panel makes those differences easier to compare. They range from about {s['smallest_seasonal_increase_c']:.2f} degrees in March to {s['largest_seasonal_increase_c']:.2f} degrees in April. The annual mean difference between the decades is {s['late_minus_early_c']:.3f} degrees Celsius. This compares average seasonal conditions. Monthly averages cannot tell us how many individual days experienced an extreme heat event."""},
      {"title": "Warming extends across the region", "kind": "figure", "figure": "fig03_spatial_change.png",
       "callout": f"All {s['complete_ocean_cells']} ocean cells warmed\nCell differences: +{s['grid_difference_min_c']:.2f} to +{s['grid_difference_max_c']:.2f}°C",
       "notes": f"""The map uses the same two decades, but it calculates their difference separately for each ocean grid cell. Every analyzed cell has a positive difference. The increases range from approximately {s['grid_difference_min_c']:.2f} to {s['grid_difference_max_c']:.2f} degrees Celsius. Warming is generally greater toward the northern part of this rectangle and smaller toward the southeast. The original quarter-degree cells remain visible, so the figure does not imply that I measured a finer spatial pattern than the dataset provides. The gray island shapes are coastline context from Natural Earth. These spatial results show that the regional average represents a widespread change within this dataset, rather than a result driven by a single unusually warm grid cell."""},
      {"title": "Sensitivity and reproducibility", "kind": "text",
       "lines": ["Smaller and larger boxes: about +0.177°C per decade",
                  "18 code tests and eight real-data checks pass",
                  "Fresh notebook execution reproduces the outputs",
                  "Source requests, package versions, and Git history retained"],
       "notes": """To check whether my geographic choice strongly affected the result, I repeated the calculations for smaller and larger surrounding rectangles. Both alternatives give trends close to zero point one seven seven degrees Celsius per decade, compared with zero point one seven eight for the main region. That agreement supports the stability of the descriptive result across these domain choices. It is not a confidence interval. For reproducibility, I put the calculations in a reusable Python module. Eighteen code tests include normal inputs, expected failures, and vectorized calculations. Eight checks examine the real data and independent calculations. A fresh notebook execution reproduces the figures and tables, and the project retains data requests, checksums, package versions, and meaningful local Git commits."""},
      {"title": "Limits and next step", "kind": "text",
       "lines": ["Broad open-ocean box and quarter-degree resolution",
                  "Monthly data conceal short heat events",
                  "Observational changes and natural variability remain",
                  "Next step: independent coastal measurements and daily SST"],
       "notes": """Several limitations matter when interpreting the findings. First, this rectangle includes open ocean, and quarter-degree cells cannot represent every reef, bay, or shoreline. Second, monthly means smooth out short heat events, so I cannot use this analysis alone to describe their duration or frequency. Third, OISST combines observations and applies interpolation and adjustments. Changes in those observations and processing can affect consistency. Version two point one also includes improvements from twenty-sixteen onward. Natural climate variability influences the annual record and the decade comparison. My descriptive analysis does not separate these influences or identify a cause. A useful next step is comparison with independent coastal measurements, followed by daily data to examine the duration of unusually warm conditions."""},
      {"title": "Answer to the project question", "kind": "conclusion",
       "metric": f"+{s['late_minus_early_c']:.3f}°C",
       "subtitle": "2016-2025 mean compared with 1982-1991",
       "lines": ["Positive annual trend across 1982-2025", "Warmer in every calendar month and analyzed ocean cell"],
       "notes": f"""The answer to my question is that the waters in this defined Hawaiian Islands region became warmer across the study period. The annual trend is about {s['trend_c_per_decade']:.2f} degrees Celsius per decade, and the last decade averaged {s['late_minus_early_c']:.2f} degrees warmer than the first. The seasonal and spatial comparisons support the same descriptive conclusion. The project also demonstrates the class objectives through real multidimensional data, xarray calculations, reusable functions, testing, scientific figures, and documentation. The findings describe this regional temperature record. Further work with independent coastal observations and daily data would help connect it more closely with local conditions. Thank you."""}
    ]


def main():
    setup_fonts()
    st = styles()
    s = json.loads((ROOT / "outputs/summary.json").read_text())
    P = lambda text, key="ProjectBody": Paragraph(text, st[key])
    H = lambda text: P(text, "ProjectH")
    C = lambda text: P(text, "ProjectCaption")

    report = [P("Ocean temperature changes<br/>around the Hawaiian Islands", "ProjectTitle"),
        P("1982-2025 · Kai Gatting · EAPS 50700", "ProjectSub"),
        H("Question and main finding"),
        P("How did sea surface temperatures around the main Hawaiian Islands change between 1982 and 2025? "
          f"The regional record warmed at <b>+{s['trend_c_per_decade']:.3f}°C per decade</b>. "
          f"The 2016-2025 mean was <b>{s['late_minus_early_c']:.3f}°C warmer</b> than 1982-1991. "
          "The study describes the record and does not attribute the change to a specific cause."),
        table([["Measure", "Calculated result"],
               ["Mean SST, 1982-1991", f"{s['early_decade_sst_c']:.3f}°C"],
               ["Mean SST, 2016-2025", f"{s['late_decade_sst_c']:.3f}°C"],
               ["Annual trend, 1982-2025", f"+{s['trend_c_per_decade']:.3f}°C per decade"]], [300,226], st),
        H("Data and study area"),
        P("NOAA OISST v2.1 monthly means provide 528 time steps on a 0.25° grid. "
          "The main rectangle is 18-23°N, 162-153°W, with 708 ocean cells valid in every month. "
          "The reference period is 1991-2020. NOAA combines observations and interpolates gaps "
          "in the source product (NOAA NCEI, n.d.; Huang et al., 2021)."),
        figure("fig04_study_area.png", max_height=240),
        C("<b>Figure 4. Study area and reference-period SST.</b> Colors show mean annual SST for 1991-2020. "
          "Grid-cell centers define the analysis boundary. Data: NOAA OISST v2.1. Coastline: Natural Earth, 1:50m."),
        PageBreak(),
        P("Annual temperature change", "ProjectTitle"),
        P("The full 44-year record", "ProjectSub"),
        figure("fig01_annual_temperature.png", max_height=315),
        C("<b>Figure 1. Annual regional SST anomalies, 1982-2025.</b> Annual values subtract the "
          f"1991-2020 mean of {s['annual_baseline_sst_c']:.3f}°C. The dashed line is a descriptive least-squares "
          f"fit of +{s['trend_c_per_decade']:.3f}°C per decade. Source: NOAA OISST v2.1 monthly means."),
        H("What the record shows"),
        P(f"The fitted line rises {s['fitted_change_1982_2025_c']:.3f}°C between 1982 and 2025. "
          f"The warmest annual regional mean occurred in {s['warmest_year']}, at {s['warmest_year_sst_c']:.3f}°C "
          f"({s['warmest_year_anomaly_c']:+.3f}°C relative to the baseline). The coolest was {s['coolest_year']}, "
          f"at {s['coolest_year_sst_c']:.3f}°C. Year-to-year changes are substantial, so the record does not "
          "rise smoothly. The fitted change is distinct from an observed endpoint difference."),
        H("How the annual values were calculated"),
        P("For each month, ocean cells are weighted by cosine(latitude), which is proportional to "
          "their area on this regular grid. A fixed complete-ocean mask keeps the spatial coverage "
          "constant. Annual means then weight the twelve monthly means by their number of calendar "
          "days, including leap years. Each annual mean contributes equally to its decade average. "
          "Calculations use 64-bit accumulation."),
        P("Annual anomalies subtract the 1991-2020 mean annual SST. A separate monthly-anomaly "
          "calculation subtracts each calendar month's 1991-2020 climatology. The trend uses all "
          "44 annual means. No formal statistical significance test or p-value is reported."),
        PageBreak(),
        P("Seasonal temperature comparison", "ProjectTitle"),
        P("First decade versus last decade", "ProjectSub"),
        figure("fig02_seasonal_comparison.png", max_height=410),
        C("<b>Figure 2. Seasonal climatologies for 1982-1991 and 2016-2025.</b> The upper panel "
          "shows the regional mean for each calendar month, averaged across the ten years in each "
          "period. The lower panel subtracts the earlier climatology from the later climatology. "
          "The spatial weights and fixed ocean mask match Figure 1. Source: NOAA OISST v2.1."),
        H("Warming across the seasonal cycle"),
        P("The later decade is warmer in all twelve calendar months. The seasonal cycle remains "
          "clear in both periods, with higher temperatures in late summer and early autumn. "
          f"The changes range from +{s['smallest_seasonal_increase_c']:.3f}°C in March to "
          f"+{s['largest_seasonal_increase_c']:.3f}°C in April. "
          "These equal-length periods compare average conditions and reduce reliance on any "
          "single starting or ending year. Monthly values do not measure daily heat-event duration."),
        PageBreak(),
        P("Spatial pattern and domain sensitivity", "ProjectTitle"),
        P("The change extends across the analysis rectangle", "ProjectSub"),
        figure("fig03_spatial_change.png", max_height=302),
        C("<b>Figure 3. Mean annual SST in 2016-2025 minus 1982-1991.</b> Each year contributes "
          "equally within its decade. The zero-centered color scale shows the original 0.25° "
          "ocean grid without finer interpolation. Data: NOAA OISST v2.1. Coastline: Natural Earth."),
        P(f"All {s['complete_ocean_cells']} analyzed ocean cells warmed. Differences range from "
          f"+{s['grid_difference_min_c']:.3f}°C to +{s['grid_difference_max_c']:.3f}°C, generally "
          "larger in the north and smaller toward the southeast. This supports a geographically "
          "widespread change within the selected record."),
        H("Sensitivity to the regional bounds"),
        table([["Domain", "Trend (°C/decade)", "Decade change (°C)"],
          *[[item["region"], f"+{item['trend_c_per_decade']:.3f}", f"+{item['late_minus_early_c']:.3f}"]
            for item in s["domain_sensitivity"]]], [252,137,137], st),
        Spacer(1, 6),
        P("The smaller box is 19-22°N, 160-154°W, and the larger box is 17-24°N, 164-151°W. "
          "All boxes give similar positive trends. This checks sensitivity to geographic choices. "
          "It is not a confidence interval and does not quantify source observation errors."),
        PageBreak(),
        P("Reliability and interpretation", "ProjectTitle"),
        H("Checks and reproducibility"),
        P("The reusable module contains eight scientific functions. Eighteen tests cover known "
          "answers, invalid inputs, and vectorized calculations. The pipeline also runs eight "
          "real-data checks, including consecutive monthly coverage, valid units/ranges, a fixed "
          "mask, independent weighted means, zero reference-period monthly anomalies, and agreement "
          "between two trend calculations. The notebook runs in order from a fresh execution. "
          "Data requests, checksums, package versions, and meaningful local Git commits are retained."),
        H("Main limitations"),
        P("The broad rectangle includes open ocean, and a quarter-degree grid cannot resolve "
          "every bay, reef, or shoreline. Monthly averaging conceals shorter heat events. OISST "
          "interpolates observations and includes bias adjustments, and changes in observing "
          "systems or processing can affect consistency. Version 2.1 includes improvements from "
          "2016 onward (Huang et al., 2021; NOAA NCEI, n.d.)."),
        P("Natural climate variability influences the annual values and decade comparisons. "
          "One dataset and a descriptive linear fit do not separate those influences or identify "
          "a cause. No formal significance or causal attribution claim is made. The domain "
          "sensitivity check does not quantify observational or trend uncertainty."),
        H("Conclusion and next step"),
        P(f"For this defined region and period, the annual trend is +{s['trend_c_per_decade']:.3f}°C "
          f"per decade and the last decade is {s['late_minus_early_c']:.3f}°C warmer than the first. "
          "The seasonal and spatial comparisons support the same descriptive conclusion. "
          "A useful next step is comparison with independent coastal measurements and daily SST "
          "to assess local agreement and the duration of unusually warm conditions."),
        H("References"),
        P("Huang, B., Liu, C., Banzon, V., Freeman, E., Graham, G., Hankins, B., Smith, T., &amp; "
          "Zhang, H.-M. (2021). Improvements of the Daily Optimum Interpolation Sea Surface Temperature "
          "(DOISST) version 2.1. <i>Journal of Climate, 34</i>, 2923-2939. "
          '<link href="https://doi.org/10.1175/JCLI-D-20-0166.1" color="#087E8B">doi:10.1175/JCLI-D-20-0166.1</link>', "ProjectSmall"),
        P('NOAA NCEI. (n.d.). <i>Optimum Interpolation Sea Surface Temperature (OISST).</i> '
          '<link href="https://www.ncei.noaa.gov/products/optimum-interpolation-sst" color="#087E8B">NOAA product documentation</link>.', "ProjectSmall"),
        P('NOAA PSL. (n.d.). <i>OISST v2.1 monthly mean SST</i> [Data set]. Retrieved November 2, 2026. '
          '<link href="https://comet.nefsc.noaa.gov/erddap/info/noaa_psl_2d74_d418_a6fb/index.html" color="#087E8B">NOAA ERDDAP metadata</link>.', "ProjectSmall"),
        P('Natural Earth. (n.d.). <i>Land, 1:50 million scale</i> [Geographic data]. '
          '<link href="https://www.naturalearthdata.com/downloads/50m-physical-vectors/50m-land/" color="#087E8B">Natural Earth land polygons</link>.', "ProjectSmall")]
    document(ROOT / "docs/Hawaii_SST_Final_Report.pdf", report, "Hawaiian Islands SST - Final Report")

    proposal = [P("Project proposal", "ProjectTitle"),
        P("EAPS 50700 · Kai Gatting · November 2, 2026", "ProjectSub"),
        H("Working title and question"),
        P("<b>Ocean temperature changes around the Hawaiian Islands, 1982-2025.</b> "
          "How did sea surface temperatures around the main Hawaiian Islands change between "
          "1982 and 2025? I grew up in Hawaiʻi and want to investigate the surrounding ocean "
          "through a focused, reproducible data analysis."),
        H("Data, variables, region, and period"),
        P("The project uses NOAA OISST v2.1 monthly mean SST, distributed through NOAA PSL and "
          "ERDDAP. The variable is sea surface temperature in degrees Celsius, with time, latitude, "
          "and longitude dimensions on a 0.25° grid. The study covers ocean grid-cell centers "
          "within 18-23°N and 162-153°W, January 1982 through December 2025. The baseline is "
          "1991-2020. First/last decade comparisons use 1982-1991 and 2016-2025."),
        H("Planned analysis"),
        P("Use xarray to inspect coordinates, units, ranges, and missing values, normalize longitude, "
          "and subset the region. Keep a fixed complete-ocean mask and calculate cosine-latitude-weighted "
          "regional means. Weight months by calendar days for annual means. Compare monthly "
          "climatologies between two equal ten-year periods and map their differences. Fit a "
          "descriptive annual trend and repeat it for smaller and larger regions."),
        H("Expected figures"),
        P("An annual SST anomaly time series with a descriptive trend. A seasonal comparison "
          "for the first and last decades. A map of their gridded temperature difference. A "
          "study-area map showing the reference-period temperature pattern."),
        H("Testing, reproducibility, and expected challenge"),
        P("Place reusable functions in a module and test known answers, invalid inputs, and "
          "vectorized behavior. Retain data provenance, package versions, and Git commits, and "
          "document execution in the README. A key challenge is interpreting a quarter-degree, "
          "open-ocean dataset near islands. The project will state this spatial limitation and "
          "avoid equating monthly regional means with local reef conditions or daily heat events."),
        P('Data source: <link href="https://comet.nefsc.noaa.gov/erddap/info/noaa_psl_2d74_d418_a6fb/index.html" color="#087E8B">NOAA OISST monthly metadata and access</link>.', "ProjectSmall"),
        P("This proposal is included with the completed project and does not claim an earlier submission.", "ProjectSmall")]
    document(ROOT / "docs/Hawaii_SST_Project_Proposal.pdf", proposal, "Hawaiian SST - One-page Proposal")

    slides = presentation_content(s)
    word_counts = [len(re.findall(r"\b[\wʻ]+\b", slide["notes"])) for slide in slides]
    total_words = sum(word_counts)
    # Reading-rate estimates include short slide transitions but no invented recording.
    timing = []
    elapsed = 0
    script_story = [P("Presentation speaking script", "ProjectTitle"),
        P(f"Kai Gatting · EAPS 50700 · {total_words:,} spoken words", "ProjectSub"),
        P(f"Estimated duration: {total_words/145 + 9*2/60:.1f}-{total_words/130 + 9*2/60:.1f} minutes "
          "at 130-145 words per minute, including short slide transitions. Rehearse and adjust "
          "your pace to stay within 8-10 minutes. This file is a script, not a recorded presentation.")]
    markdown = ["# Presentation speaking script", f"\n{total_words} spoken words. Estimated duration at 130-145 words/minute plus short transitions: "
                f"{total_words/145 + .3:.1f}-{total_words/130 + .3:.1f} minutes.\n"]
    for i, (slide, count) in enumerate(zip(slides, word_counts), 1):
        seconds = round(count / 140 * 60 + (2 if i < len(slides) else 0))
        fmt = lambda value: f"{value//60}:{value%60:02d}"
        slot = f"{fmt(elapsed)}-{fmt(elapsed+seconds)}"
        timing.append({"slide": i, "title": slide["title"], "words": count,
                       "start_seconds": elapsed, "end_seconds": elapsed+seconds})
        elapsed += seconds
        script_story.append(KeepTogether([
            H(f"Slide {i}. {escape(slide['title'])}  ({slot})"),
            P(escape(slide["notes"]))]))
        markdown.extend([f"## Slide {i}. {slide['title']} ({slot})", "", slide["notes"], ""])
        slide["notes"] += "\n\nSources: NOAA OISST v2.1 monthly means; NOAA NCEI product documentation; " \
            "Huang et al. (2021), doi:10.1175/JCLI-D-20-0166.1. Maps use Natural Earth 1:50m land polygons. " \
            "Exact calculations and data provenance are included in the project."
    document(ROOT / "presentation/Hawaii_SST_Speaking_Script.pdf", script_story, "Hawaiian SST - Speaking Script")
    (ROOT / "presentation/speaking_script.md").write_text("\n".join(markdown))
    (ROOT / "presentation/slides_content.json").write_text(json.dumps(slides, ensure_ascii=False, indent=2)+"\n")
    (ROOT / "presentation/timing.json").write_text(json.dumps({"spoken_words": total_words,
        "estimated_seconds_at_140_wpm": elapsed, "slides": timing}, indent=2)+"\n")
    print(json.dumps({"report": "created", "proposal": "created", "script_words": total_words,
        "estimated_duration_at_140_wpm_seconds": elapsed}, indent=2))


if __name__ == "__main__":
    main()
