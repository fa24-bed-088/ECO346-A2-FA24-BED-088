# ECO346 Assignment 2: FA24-BED-088

Countries: **Chad** (focus), Japan, Albania, Algeria, Malta, Pakistan.

Code: `code/assignment2.py` (Python). It reads the three files directly from the course repository.

    pip install numpy pandas scipy matplotlib
    python code/assignment2.py

## Question 1. Ranking the world three ways

![Figure 1](figures/figure1_ranks.svg)

| Focus country | I1 | I2 | I3 |
|---|---|---|---|
| Chad (rank out of 137) | 137 | 137 | 137 |

Q1 (about 120 words)
Total places moved by your six, I1 to I2 (formula): 11. I1 to I3 (indicators): 33. Indicators matter more.
Algeria 82 to 94 and Pakistan 116 to 128 under I3 (low women's participation: 14% and 24%).
Why: the first five scores are strongly correlated, so a geometric mean ranks much like an arithmetic one. Women's participation is nearly uncorrelated with them, so it adds new information.
Geometric mean penalises uneven profiles: Albania (balanced) goes 42 to 37.
Caveat to explain: a rank depends on the chosen indicators and method; it is not a measure of overall progress or welfare, and a rank gap does not show how big the score gap is.

## Question 2. How the indicators move together

![Figure 2a](figures/figure2a_heatmap.svg)
![Figure 2b](figures/figure2b_profiles.svg)

Least correlated indicator: **women's labor force participation (lfp_female)**.

Q2 (about 120 words)
(i) lfp_female: average |Spearman| with the other seven is 0.04 (the others are 0.56 to 0.70). In an index it adds a separate dimension and can reorder countries.
(ii) Albania: GDP score 0.81 equals the median, but tertiary score 0.84 is far above the median 0.53, although tertiary and income correlate at 0.76.
(iii) Small multiples: easy to read one country's whole profile against the median; harder to compare the six on a single indicator because they are in separate panels.

## Question 3. One country, four views

![Figure 3](figures/figure3_chad.svg)

Base year: **2003**. Average annual growth, 1950-2022: **0.75%**.

Q3 (about 150 words)
(i) Log axis: equal distances mean equal percentage changes, so the 1979-81 collapse and the 2004 jump can be compared fairly. Linear shows absolute dollars and makes the later years look dominant.
(ii) 2003: Chad began exporting oil that year. 2022 index = 151. Other bases: 1950 = 100 gives 2022 = 171; 1981 (lowest) gives 267 (looks like a boom); 2014 (peak) gives 76 (looks like decline).
(iii) The centered average needs two years on each side, so it stops in 2020. The HP trend runs to 2022, but its end points are one-sided and can be revised when new data arrive. It also smooths more: in 2018 it is 7.38 against 7.35 for the average (log units). Both are falling.

## Question 4. Six countries among the world's trajectories

![Figure 4a](figures/figure4a_trajectories.svg)
![Figure 4b](figures/figure4b_event_time.svg)
![Figure 4c](figures/figure4c_sigma.svg)

| Measure | Value |
|---|---|
| Doubling year, Chad | 2010 |
| SD of log GDP per capita, six countries, 1950 | 0.48 |
| SD of log GDP per capita, six countries, 2022 | 1.24 |

The standard deviations are sample standard deviations (n - 1).

Q4 (about 150 words)
(i) Diverged: six-country SD 0.48 to 1.24; world 0.94 to 1.27. Your six spread out much faster. Not steady: peak 1.37 in 2000, down to 1.11 in 2010, then up.
(ii) 4b lines up countries at their own doubling dates (Japan 1960, Chad 2010) and shows what happened next: Japan and Malta kept growing fast; Albania and Algeria stalled for long periods; Chad fell back to 81 (its 2022 income is below double its 1950 level again).
(iii) Six countries are not a random or large sample; one country (e.g. Chad or Japan) can move the SD a lot. It says nothing about world convergence by itself.
