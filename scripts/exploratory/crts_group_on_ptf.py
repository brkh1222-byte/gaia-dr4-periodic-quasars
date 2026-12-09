"""EXPLORATORY (not pre-registered). The 34 Graham+2015 candidates of the forecast group were
conditioned on their CRTS light curves and show no excess. Here the SAME objects are scored
as if CRTS had been unavailable: conditioned on PTF/iPTF R data only, exactly like the
forecast_alt group (same code path: lightcurves.discovery_data fallback, frozen.py fits,
analyze_dr4.analyse). If the excess of forecast_alt comes from conditioning on sparse PTF
data, it should appear here too.
Output: results/exploratory/crts_group_on_ptf/ (frozen_params.csv, scores.csv, population.json)
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import config as C  # noqa: E402
import models as M  # noqa: E402
import lightcurves as LCm  # noqa: E402
import frozen as F  # noqa: E402
import analyze_dr4 as A  # noqa: E402

LCm.load_crts = lambda cid, ra, dec: None          # pretend CRTS is unavailable
out = C.RESULTS / "exploratory" / "crts_group_on_ptf"; out.mkdir(parents=True, exist_ok=True)
fp0 = pd.read_csv(C.RESULTS / "frozen" / "frozen_params.csv")
ids = fp0[(fp0.group == "forecast") & (fp0["sample"] == "Graham2015")].cand_id
cand = pd.read_csv(C.CANDIDATES_CSV).merge(pd.read_csv(C.RAW / "dr3_mean_g.csv"), on="cand_id", how="left")
params = []
for _, row in cand[cand.cand_id.isin(ids)].iterrows():
    lc, win, info = LCm.discovery_data(row)
    if lc is None:
        print(row.cand_id, "no PTF data:", info.get("reason")); continue
    P = float(row["period_d"])
    sp = row["period_err_d"] if np.isfinite(row["period_err_d"]) else C.SIGMA_P_FRAC_DEFAULT * P
    rng = np.random.default_rng(F.cid_seed(row.cand_id) + 1)
    hD = M.fit_hyper(lc, "D", rng=rng)
    hS = M.fit_hyper(lc, "S", period=P, sigma_p=sp, rng=rng)
    params.append(dict(cand_id=row.cand_id, sample=row["sample"], group="forecast", name=row["name"],
                       period_d=P, period_err_sensitivity_d=sp, disc_survey=info["survey"],
                       n_disc_nights=len(lc.t), disc_t_first=lc.t.min(), disc_t_last=lc.t.max(),
                       test_win_lo=win[0], test_win_hi=win[1],
                       D_sigma=hD.sigma, D_tau=hD.tau, D_jitter=hD.jitter,
                       S_sigma=hS.sigma, S_tau=hS.tau, S_jitter=hS.jitter, S_sigma_s=hS.sigma_s))
fp = pd.DataFrame(params); fp.to_csv(out / "frozen_params.csv", index=False)
print(len(fp), "of", len(ids), "have PTF data; median nights", fp.n_disc_nights.median())
for tag, kw in (("", {}), ("_shuffle", {"shuffle_periods": True})):
    df, pop = A.analyse(fp, C.DATA / "gaia_epochs", Path(str(out) + tag), 1000, ("forecast",), h4=False, **kw)
    print(tag or "published periods", json.dumps(pop["H1"], default=float))
