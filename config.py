"""
Shared configuration for the CAL FIRE vs Pyregence ERA5-WRF FRSM validation.

WHY ERA5-WRF instead of LOCA2?
  - ERA5-WRF uses OBSERVED historical climate (ERA5 reanalysis, dynamically
    downscaled by WRF). This isolates the fire model's skill from any
    climate model bias.
  - LOCA2 uses projected climate from GCMs. Any GCM bias in temperature,
    humidity, or wind propagates into the fire simulation, making it
    impossible to tell if discrepancies are from the fire model or the
    climate input.
  - The Westerling et al. report validated FRSM against ERA5-WRF with
    10,000 iterations (Table 4.2: Pearson R=0.85, Spearman rho=0.69).
    We replicate and extend that analysis here.

Edit DATA_ROOT to match your local storage path.
"""
from pathlib import Path

# ── Root data directory (edit this) ──────────────────────────────────────────
DATA_ROOT = Path(r"E:\Data2_14TB\zcao\CAL_FIRE\data")

# ── CAL FIRE observations ───────────────────────────────────────────────────
CALFIRE_URL = (
    "https://34c031f8-c9fd-4018-8c5a-4159cdff6b0d-cdn-endpoint.azureedge.net"
    "/-/media/calfire-website/what-we-do/fire-resource-assessment-program---frap"
    "/gis-data/2025/fire241gdb.zip"
)
CALFIRE_ZIP      = DATA_ROOT / "fire241gdb.zip"
CALFIRE_LAYER    = "firep24_1"
CALFIRE_PARQUET  = DATA_ROOT / "calfire_1984_2020_400ha.parquet"

# ── Pyregence ERA5-WRF FRSM simulation ──────────────────────────────────────
ERA5WRF_BASE     = "https://data.pyregence.org/wg4/CEC-Submitted/era5wrf"
ERA5WRF_DIR      = DATA_ROOT / "era5wrf"
RDS_FILENAME     = "fireList_Iter0001-10000_1950-2021.rds"

# ERA5-WRF is a single climate realization (observed), not multiple GCMs.
# The FRSM was run with 10,000 stochastic iterations on this one climate.

# ── Validation parameters ────────────────────────────────────────────────────
# The FRSM models fires > 404 ha (≈ 1,000 acres). We filter CAL FIRE to
# match this threshold for a fair comparison.
YEAR_MIN     = 1984       # start of MTBS/CAL FIRE reliable record
YEAR_MAX     = 2020       # end of ERA5-WRF historical climate
YEARS        = list(range(YEAR_MIN, YEAR_MAX + 1))

HA_THRESHOLD = 404        # FRSM minimum fire size (hectares)
HA_PER_ACRE  = 0.404686
ACRE_PER_HA  = 2.47105

N_ITERATIONS = 10000      # number of Monte Carlo iterations in ERA5-WRF run

# ── Output paths ─────────────────────────────────────────────────────────────
OUTPUT_DIR   = DATA_ROOT / "validation_era5wrf"
