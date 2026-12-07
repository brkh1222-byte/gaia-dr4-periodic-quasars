"""Amendment 1, section F: sensitivity analysis 'rawerr' = the primary analysis with the DR4
flux errors as published (no DPAC renormalisation). Calls the frozen src/analyze_dr4.analyse
with the primary options on data/gaia_epochs_rawerr/. Output: results/dr4_rawerr/.
Usage: .venv/bin/python scripts/run_rawerr.py"""
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import config as C  # noqa: E402
import analyze_dr4 as A  # noqa: E402

fp = pd.read_csv(C.RESULTS / "frozen" / "frozen_params.csv")
df, pop = A.analyse(fp, C.DATA / "gaia_epochs_rawerr", C.RESULTS / "dr4_rawerr", 1000,
                    ("forecast",), h4=False)
print(df.groupby(["sample", "status"]).size())
print(json.dumps(pop, indent=1, default=float)[:3000])
