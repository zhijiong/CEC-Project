# CAL FIRE vs Pyregence ERA5-WRF FRSM Validation

Validates the Westerling Fire Risk Simulation Model (FRSM) against observed
California wildfire perimeters, using the ERA5-WRF observed climate realization
with 10,000 stochastic iterations.

## Why ERA5-WRF (not LOCA2)?

| | ERA5-WRF | LOCA2 |
|--|----------|-------|
| Climate input | Observed (ERA5 reanalysis + WRF) | Projected (GCM + statistical downscaling) |
| What you're testing | Fire model skill only | Fire model + climate model combined |
| Iterations | 10,000 | 2,000 per GCM × 17 GCMs |
| Time span | 1950–2021 | 2000–2100 |
| Used by authors | Yes (Table 4.2, Figures 4.4–4.6) | No (only for projections) |

## Project structure

```
era5wrf_validation/
├── config.py                              # Paths, URLs, parameters
├── 01_download_calfire.ipynb              # Download CAL FIRE FRAP perimeters
├── 02_download_era5wrf.ipynb              # Download ERA5-WRF fireList + BurnRasters
├── 03_validate_era5wrf_vs_obs.ipynb       # Full validation (7 metrics)
└── README.md
```

## Quickstart

1. Edit `DATA_ROOT` in `config.py`
2. Run notebooks in order: 01 → 02 → 03
3. Outputs land in `DATA_ROOT/validation_era5wrf/`

## Validation metrics

| # | Metric | What it tests |
|---|--------|---------------|
| 1 | Annual burned area (ensemble bands) | Does the ensemble bracket observations? |
| 2 | Correlation (Table 4.2 reproduction) | Pearson R, Spearman ρ, Kendall τ |
| 3 | Interannual variability (CV) | Does the model reproduce year-to-year fluctuations? |
| 4 | Fire size CCDF | Is the fire size distribution realistic? |
| 5 | Annual fire count | Number of large fires per year |
| 6 | Rank histogram | Is the ensemble well-calibrated? |
| 7 | Seasonal cycle | Monthly fire occurrence (sim has month/day) |

## How to interpret the validation figures

The validation notebook writes figures to `DATA_ROOT/validation_era5wrf/`.
Each figure compares CAL FIRE observed large fires (red) with the
Pyregence/FRSM ERA5-WRF stochastic ensemble (blue). The model output is not a
single deterministic forecast: it is 10,000 plausible realizations of fire
activity under the same observed climate sequence. For that reason, most
figures should be read as a comparison between one observed history and a
simulated distribution.

### `fig_annual_burned_area.png`

This figure compares total statewide burned area by year. The red line is the
observed CAL FIRE burned area for fires at least 404 ha. The blue median line
is the center of the 10,000 simulated annual totals. The darker blue band is
the interquartile range, meaning the middle 50% of simulations. The lighter
blue band is the 5th to 95th percentile range, meaning 90% of simulations.

If the red observed line usually falls inside the blue bands, the ensemble is
capturing the plausible range of annual burned area. Years where the red line
is far above the blue range indicate observed fire years that the model
underestimated. This is especially important for years dominated by unusual
ignition patterns, extreme wind events, or lightning outbreaks, because FRSM
does not explicitly reproduce every real ignition event. If the blue median
tracks the ups and downs of the red line, the model is capturing the timing of
high- and low-fire years. If the bands are consistently too high or too low,
that suggests systematic bias in simulated burned area.

### `fig_scatter_sim_vs_obs.png`

This figure summarizes the annual burned-area relationship as a scatter plot.
Each point is one year. The x-axis is the median simulated burned area for
that year, and the y-axis is the observed CAL FIRE burned area. The dashed
diagonal line is the 1:1 line: points on that line mean the simulation median
equals the observation.

Points above the line mean the model underpredicted burned area for that year.
Points below the line mean the model overpredicted burned area. A tight cloud
around the line means the model has strong year-to-year skill. A positive
Spearman correlation means the model tends to rank severe fire years higher
than mild fire years, even if the exact burned area differs. The log Pearson
correlation is useful because burned area is highly skewed: a few very large
years can otherwise dominate the raw correlation.

### `fig_cv_comparison.png`

This figure compares interannual variability using the coefficient of
variation (CV), which is the standard deviation divided by the mean. The red
vertical line is the observed CV from the CAL FIRE annual burned-area record.
The blue histogram is the distribution of CV values across the 10,000 model
iterations.

If the red line falls near the middle of the blue histogram, the model
reproduces the observed amount of year-to-year variability. If the red line is
to the right of most simulated values, observations are more variable than the
model, meaning the model may smooth out extreme fire years. If the red line is
to the left, the model is more variable than observed. A low simulated CV is
consistent with a model that captures climate-driven fire potential but misses
some real-world ignition clustering, suppression effects, or rare event
sequences.

### `fig_fire_size_ccdf.png`

This figure compares the fire-size distribution using an exceedance curve, or
CCDF. The x-axis is fire size in hectares. The y-axis is the probability that a
fire is at least that large. Both axes are logarithmic so that small, medium,
large, and extreme fires can be compared in one view.

Where the simulated and observed curves overlap, the model is reproducing the
frequency of fires of that size. If the blue simulated curve is above the red
observed curve at large sizes, the model produces too many very large fires.
If the blue curve is below the red curve, the model underproduces very large
fires. The right tail is especially important because statewide burned area is
often controlled by a small number of very large fires. The notebook uses the
`cleanSize` field so that unphysical simulated fire-size outliers are capped
before this comparison.

### `fig_annual_fire_count.png`

This figure compares the number of large fires per year, using the same
ensemble-band structure as the burned-area plot. The red line is the observed
annual count of CAL FIRE fires at least 404 ha. The blue median and percentile
bands show the simulated annual count distribution.

This plot separates frequency from total area. A year can have many large
fires but moderate burned area, or a small number of fires that become very
large. If the fire-count plot matches observations while the burned-area plot
does not, the model may be getting ignition frequency roughly right but fire
growth or final size wrong. If the burned-area plot matches but the count plot
does not, the model may be compensating with too many small large-fires or too
few very large fires.

### `fig_rank_histogram.png`

This figure checks ensemble calibration. For each year, the observed burned
area is ranked within that year's 10,000 simulated burned-area values. A rank
near 0 means the observation is lower than almost all simulations. A rank near
1 means the observation is higher than almost all simulations. A rank near 0.5
means the observation is near the middle of the ensemble.

For a well-calibrated ensemble, the histogram should be roughly flat: observed
years should fall sometimes low, sometimes high, and sometimes near the
middle of the simulated distribution. A U-shaped histogram means the ensemble
is too narrow and observations often fall outside its range. An inverted U
means the ensemble is too wide. A histogram concentrated near 0 means the
model tends to overestimate burned area. A histogram concentrated near 1 means
the model tends to underestimate burned area.

### `fig_seasonal_cycle.png`

This figure compares the month-of-year distribution of large fires. The red
bars show the observed fraction of fires by ignition month using CAL FIRE
`ALARM_DATE`. The blue bars show the simulated fraction of fires by month from
the ERA5-WRF fire list.

The goal is to see whether the model places fire occurrence in the correct
season, not whether it matches the exact number of fires in a given month. If
the simulated peak occurs too early, the model may be too sensitive to spring
or early-summer conditions. If the peak occurs too late, it may be emphasizing
late-season drying too strongly. Differences in autumn are especially
important in California because wind-driven events can produce large burned
area late in the fire season.

## Key methodological choices

- **Fire size threshold: 404 ha** — matches the FRSM's large-fire definition
- **`cleanSize` column** — caps fire sizes at 3M ha to exclude unphysical GPD tail events
- **Years 1984–2020** — satellite-era fire mapping (MTBS) begins 1984
- **Vegetation fixed at 2020** — the ERA5-WRF run is uncoupled from LUCAS

## Dependencies

```
geopandas fiona shapely pyproj
pandas numpy matplotlib scipy
pyreadr requests beautifulsoup4
```
