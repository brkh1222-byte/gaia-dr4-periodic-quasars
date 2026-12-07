"""EXPLORATORY (not pre-registered): negative control for the secondary forecast_alt group.
Periods are permuted among the forecast_alt candidates (same procedure as the registered
'shuffle' control for the forecast group). Output: results/dr4_alt_shuffle/."""
import json, sys
from pathlib import Path
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import config as C  # noqa: E402
import analyze_dr4 as A  # noqa: E402
fp = pd.read_csv(C.RESULTS / "frozen" / "frozen_params.csv")
df, pop = A.analyse(fp, C.DATA / "gaia_epochs", C.RESULTS / "dr4_alt_shuffle", 1000,
                    ("forecast_alt",), h4=False, shuffle_periods=True)
print(json.dumps(pop, indent=1, default=float)[:1500])
