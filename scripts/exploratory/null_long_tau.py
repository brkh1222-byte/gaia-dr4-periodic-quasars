"""EXPLORATORY (not pre-registered). Does a red-noise process with a longer damping time than
the one fitted to the short discovery baseline produce the excess seen in the forecast_alt group?

Same end-to-end procedure as src/simulate_null.run_template (selection at the published period
with the candidate's frozen fits, hyperparameters refitted on the fake, conditional p-value),
except that the simulated truth is a DRW with tau_true = F * tau_fit and
sigma_true = sqrt(F) * sigma_fit. This keeps the short-lag variability (sigma^2/tau) of the
fitted model and adds power on long time-scales.

Usage: .venv/bin/python scripts/exploratory/null_long_tau.py F [groups] [k] [workers]
Output: results/exploratory/null_long_tau_F<F>_<groups>.csv
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
import config as C  # noqa: E402
import models as M  # noqa: E402
import score as S  # noqa: E402
import simulate_null as SN  # noqa: E402


def run(args):
    cid, k, seed, F, fdir = args
    import frozen
    rng = np.random.default_rng(seed)
    row, lc, hypS, hypD, t_g, e_g = frozen.load_template(cid, fdir)
    t_all = np.concatenate([lc.t, t_g]); n_o = len(lc.t)
    pg = SN.Periodogram(lc.t, lc.e, lc.survey, lc.n_surveys, hypS, hypD, np.array([hypS.period]))
    dz_real = pg.dlnZ(lc.y[:, None])[0, 0]
    acc, pool, n_trials = [], [], 0
    while len(acc) < k and n_trials < SN.N_TRIALS_MAX:
        X = M.simulate_drw(t_all, hypD.sigma * np.sqrt(F), hypD.tau * F, rng, SN.BATCH)
        Yo = (np.median(lc.y) + X[:, :n_o] + lc.e * rng.standard_normal((SN.BATCH, n_o))
              + hypD.jitter * rng.standard_normal((SN.BATCH, n_o))).T
        best = pg.dlnZ(Yo)[0]
        for b in np.where(best >= dz_real)[0]:
            acc.append((best[b], X[b], Yo[:, b].copy()))
        top = np.argsort(best)[-k:]
        pool = sorted(pool + [(best[b], X[b], Yo[:, b].copy()) for b in top], key=lambda z: -z[0])[:k]
        n_trials += SN.BATCH
    relaxed = len(acc) < k
    if relaxed:
        acc = pool
    rows = []
    for dzv, x, yo in acc[:k]:
        fake = M.LightCurve(lc.t, yo, lc.e, lc.survey)
        hD = M.fit_hyper(fake, "D", n_starts=2, rng=rng)
        hS = M.fit_hyper(fake, "S", period=hypS.period, n_starts=2, rng=rng)
        s = np.exp(C.SCALE_PRIOR_SIGMA_LN * rng.standard_normal())
        j = abs(C.JITTER_GAIA_PRIOR_SIGMA * rng.standard_normal())
        c = SN.OFFSET_SIM_SIGMA * rng.standard_normal()
        y_g = np.median(lc.y) + c + s * x[n_o:] + np.sqrt(e_g**2 + j**2) * rng.standard_normal(len(t_g))
        sc = S.CandidateScorer(fake, hS, hD, t_g, e_g)
        lnb = float(sc.lnB(y_g[None])[0])
        p = S.null_pvalue(lnb, sc.null_lnB(SN.N_COND, rng))
        rows.append(dict(template=cid, F=F, lnB=lnb, p=p, tau_true=hypD.tau * F, tau_fit=hD.tau,
                         sigma_fit=hD.sigma, relaxed=relaxed, n_trials=n_trials))
    return rows


if __name__ == "__main__":
    F = float(sys.argv[1]); groups = sys.argv[2] if len(sys.argv) > 2 else "forecast_alt"
    k = int(sys.argv[3]) if len(sys.argv) > 3 else 100
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    import frozen
    fdir = str(C.RESULTS / "frozen")
    ids = frozen.template_ids(fdir, tuple(groups.split(",")))
    jobs = [(cid, k, C.RANDOM_SEED + frozen.cid_seed(cid) % 1000003 + 17, F, fdir) for cid in ids]
    out = C.RESULTS / "exploratory" / f"null_long_tau_F{F:g}_{groups.replace(',', '+')}.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    from multiprocessing import get_context
    allrows = []
    with get_context("spawn").Pool(workers) as pool:
        for rows in pool.imap_unordered(run, jobs):
            allrows += rows
            d = pd.DataFrame(allrows); d.to_csv(out, index=False)
            print(f"{rows[0]['template']}: p<0.05 {np.mean([r['p'] < 0.05 for r in rows]):.3f} | "
                  f"running {d.template.nunique()} templates, rate {(d.p < 0.05).mean():.4f}", flush=True)
