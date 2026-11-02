# Presentation speaking script

1143 spoken words. Estimated duration at 130-145 words/minute plus short transitions: 8.2-9.1 minutes.

## Slide 1. Ocean temperature changes around Hawaiʻi (0:00-0:41)

My project asks how sea surface temperatures around the main Hawaiian Islands changed between 1982 and 2025. I chose this question because I grew up in Hawaiʻi and wanted to understand a change in the surrounding ocean using data I could analyze directly. I kept the project focused on temperature in one defined region. The main result is a warming trend of about zero point one eight degrees Celsius per decade. I will explain the dataset, how I calculated the regional averages, what the figures show, and the limits of that conclusion.

## Slide 2. Question and study area (0:41-1:29)

The study area is the rectangle shown on this map, from eighteen to twenty-three degrees north and one hundred sixty-two to one hundred fifty-three degrees west. It includes the main Hawaiian Islands and a substantial amount of surrounding open ocean. The colors show average sea surface temperature during the nineteen ninety-one to twenty-twenty reference period. The southern waters are generally warmer than the northern waters. This matters because a regional average combines different background conditions. I chose the geographic bounds and the first and last ten-year periods before interpreting the results. The analysis therefore has one consistent spatial definition throughout the record.

## Slide 3. NOAA monthly sea surface temperature (1:29-2:24)

I used NOAA's Optimum Interpolation Sea Surface Temperature dataset, called OISST, version two point one. NOAA combines satellite measurements with observations from platforms such as ships and buoys, adjusts differences between observing systems, and interpolates the observations onto a regular grid. I downloaded the monthly mean field distributed through NOAA's data service. The record contains five hundred twenty-eight months, starting in January nineteen eighty-two and ending in December twenty-twenty-five. The grid spacing is a quarter of a degree, and temperature is in degrees Celsius. The source has three dimensions: time, latitude, and longitude, making xarray a useful tool for this project. I saved the exact request and a file checksum so the data snapshot can be traced.

## Slide 4. Processing and independent checks (2:24-3:14)

I first inspected the coordinates, missing values, units, and numerical range. I converted longitude to the negative-west convention and selected the study rectangle. Twelve cells were missing throughout the record, leaving seven hundred eight ocean cells with complete coverage. I used that same ocean mask in every month. To calculate the regional mean, I weighted each cell by the cosine of its latitude because grid cells become smaller toward the poles. I then weighted monthly averages by their number of calendar days when calculating annual means. The pipeline checks these calculations against separate NumPy calculations. I also corrected a small precision issue by accumulating the source values in sixty-four-bit precision.

## Slide 5. Annual temperatures increased (3:14-4:12)

This figure shows annual regional temperatures as differences from the nineteen ninety-one to twenty-twenty mean. The dark line shows the annual values, while the dashed line is a least-squares fit across all forty-four years. The trend is positive 0.178 degrees Celsius per decade. Over the forty-three-year distance between nineteen eighty-two and twenty-twenty-five, that fitted line rises about 0.77 degrees. The warmest annual regional mean occurs in 2019, about 0.89 degrees above the reference mean. The record also has strong year-to-year variation, including cooler periods. A positive long-term trend does not mean that every year is warmer than the year before it. This is a descriptive fit, and I have not calculated a formal significance test.

## Slide 6. Every calendar month was warmer (4:12-5:07)

The seasonal comparison uses the first ten years, nineteen eighty-two through nineteen ninety-one, and the last ten years, twenty-sixteen through twenty-twenty-five. Comparing equal-length periods reduces the influence of a single starting or ending year. The upper panel shows the familiar seasonal cycle in both periods, with warmer conditions in late summer and early autumn. The later decade is warmer in every calendar month. The lower panel makes those differences easier to compare. They range from about 0.43 degrees in March to 0.94 degrees in April. The annual mean difference between the decades is 0.660 degrees Celsius. This compares average seasonal conditions. Monthly averages cannot tell us how many individual days experienced an extreme heat event.

## Slide 7. Warming extends across the region (5:07-5:58)

The map uses the same two decades, but it calculates their difference separately for each ocean grid cell. Every analyzed cell has a positive difference. The increases range from approximately 0.38 to 0.87 degrees Celsius. Warming is generally greater toward the northern part of this rectangle and smaller toward the southeast. The original quarter-degree cells remain visible, so the figure does not imply that I measured a finer spatial pattern than the dataset provides. The gray island shapes are coastline context from Natural Earth. These spatial results show that the regional average represents a widespread change within this dataset, rather than a result driven by a single unusually warm grid cell.

## Slide 8. Sensitivity and reproducibility (5:58-6:51)

To check whether my geographic choice strongly affected the result, I repeated the calculations for smaller and larger surrounding rectangles. Both alternatives give trends close to zero point one seven seven degrees Celsius per decade, compared with zero point one seven eight for the main region. That agreement supports the stability of the descriptive result across these domain choices. It is not a confidence interval. For reproducibility, I put the calculations in a reusable Python module. Eighteen code tests include normal inputs, expected failures, and vectorized calculations. Eight checks examine the real data and independent calculations. A fresh notebook execution reproduces the figures and tables, and the project retains data requests, checksums, package versions, and meaningful local Git commits.

## Slide 9. Limits and next step (6:51-7:44)

Several limitations matter when interpreting the findings. First, this rectangle includes open ocean, and quarter-degree cells cannot represent every reef, bay, or shoreline. Second, monthly means smooth out short heat events, so I cannot use this analysis alone to describe their duration or frequency. Third, OISST combines observations and applies interpolation and adjustments. Changes in those observations and processing can affect consistency. Version two point one also includes improvements from twenty-sixteen onward. Natural climate variability influences the annual record and the decade comparison. My descriptive analysis does not separate these influences or identify a cause. A useful next step is comparison with independent coastal measurements, followed by daily data to examine the duration of unusually warm conditions.

## Slide 10. Answer to the project question (7:44-8:27)

The answer to my question is that the waters in this defined Hawaiian Islands region became warmer across the study period. The annual trend is about 0.18 degrees Celsius per decade, and the last decade averaged 0.66 degrees warmer than the first. The seasonal and spatial comparisons support the same descriptive conclusion. The project also demonstrates the class objectives through real multidimensional data, xarray calculations, reusable functions, testing, scientific figures, and documentation. The findings describe this regional temperature record. Further work with independent coastal observations and daily data would help connect it more closely with local conditions. Thank you.
