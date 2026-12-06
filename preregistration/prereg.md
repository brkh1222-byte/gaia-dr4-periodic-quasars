# Pre-registration: a blind test of published periodic-quasar ephemerides with Gaia DR4

**Status:** registered by the first git commit that contains this file. After that commit these
files are never edited; changes go into dated files `preregistration/amendment_YYYY-MM-DD.md`.

**Timing, stated plainly.** Gaia DR4 was released on 2 December 2026 (~12:00 CET). This document
was written for a commit before that date; the researcher approved it on 6 December 2026, and it
is committed on that day, **four days after the release**. What was public before the release:
the frozen parameters and predictions (`results/frozen/`, byte-identical to the copies in this
folder; `CHECKSUMS.txt`), the analysis code at the commit named below, and the one-page summary
of the design choices (`notes/prereg_summary.md`), all pushed to the public repository on
28 November 2026 (commit `c5e8378`). Between the release and this commit, nobody working on this
project downloaded or looked at any Gaia DR4 data, DR4 papers' results on these objects, or any
analysis of them. Apart from this status block, the text below is unchanged from the draft of
28 November; where it says "before release" it describes work finished by that date.

**Repository:** https://github.com/brkh1222-byte/gaia-dr4-periodic-quasars
**Analysis code commit:** `9284e836a12399c934edb368783b747c8f73a9f9` (all code under `src/` at this commit is frozen)
**Authors:** [AUTHORS — TBD]. Drafted by Claude (AI) and reviewed by the researcher.

---

## 0. Blindness statement

At the time of this commit, nobody working on this project has downloaded or looked at any
Gaia DR4 data, or at any Gaia DR3 epoch photometry (`light_curve` DataLink products) or DR3
variability tables (`vari_*`) for any candidate. The only Gaia data used are the DR3 mean
magnitudes `phot_g_mean_mag` from `gaiadr3.gaia_source`, used for the G < 20.7 sample cut
(`data/raw/dr3_mean_g.csv`). DR3 epoch photometry stays forbidden until the primary analysis
is complete.

## 1. Question and hypotheses

**Question.** Does the published period of each periodic-quasar candidate, with phase and
amplitude taken from the discovery data alone, predict the candidate's Gaia DR4 G-band light
curve after publication better than a damped random walk (DRW) conditioned on the same data?

**What is being tested (framing, decided by the researcher: option A).** No source paper
publishes a phase or reference epoch (T0). Graham et al. (2015) and Charisi et al. (2016)
publish no period uncertainty. We therefore:

1. freeze each **published period exactly as printed**;
2. derive the **phase and amplitude from the discovery data only**, as the Gaussian-process
   posterior of the sinusoid coefficients given the light-curve data obtained **before the
   paper's arXiv v1 submission date**;
3. freeze these values (`frozen_params.csv`) and the resulting predictions
   (`frozen_predictions.csv`) before any DR4 data exist.

The test is thus a test of "published period + the phase the discovery data imply".

| ID | Statement | Test |
|---|---|---|
| H0 | The ephemerides carry no predictive information beyond red noise: per-candidate null p-values are uniform with the rate r0 below. | — |
| H1 (population) | More testable forecast candidates than expected under H0 have p < 0.05. | one-sided binomial |
| H2 (individual) | Specific candidates are better predicted by their sinusoid. | ln B > 3 and BH q < 0.05 |
| H3 (fraction) | The fraction f of testable candidates that are true periodic sources is constrained. | mixture likelihood |
| H4 (specificity) | Any H2 survivor depends on its published phase. | phase scrambling |

Expectation: mostly negative, given ZTF-based retests (Foustoul et al. 2025) and the Gaia DR3
result of El-Badry, Hogg & Rix (2026).

## 2. Samples and cuts

Candidate list: `data/candidates.csv` (source paper, table, DOI and arXiv for every row; values
not published are left blank and flagged). Positions were checked against SDSS DR16Q and
Milliquas v8.

| Group | Sample | Discovery data used | Gaia test epochs | Role |
|---|---|---|---|---|
| forecast | Graham+2015 CRTS, 111 candidates | CRTS nights before 2015-07-27 (arXiv v1) | 2015-07-27 → 2020-01-20 | **primary** (H1–H4) |
| forecast | Charisi+2016 PTF, final 33 (bold in Table 1) | PTF/iPTF Mould-R nights before 2016-04-04 (arXiv v1) | 2016-04-04 → 2020-01-20 | **primary** (H1–H4) |
| forecast_alt | Graham+2015 objects whose CRTS light curve could not be retrieved from the (intermittent) CRTS service by the freeze date | PTF/iPTF Mould-R nights before 2015-07-27 | 2015-07-27 → 2020-01-20 | secondary, reported separately (not Graham's discovery data); a pooled forecast + forecast_alt H1 with the same r0_used is a secondary analysis |
| gap | Foustoul+2025, 36 (Table B.1) + 221 (Table C.1) | CRTS (all) + ZTF g before 2025-05-10 | after the last CRTS night and before the first ZTF night | secondary, reported separately |
| — | Liu+2019 PS1 (26), Chen+2024 ZTF (3) | — | — | listed, not scored (PS1 MDS light curves not public; Chen's extended periods not tabulated) |

A candidate enters the scored set if all of these hold:
1. Gaia DR3 mean G < 20.7 (`phot_g_mean_mag` of the nearest DR3 source within 1″);
2. ≥ 10 discovery nights after cleaning, and a test window ≥ 180 d (whether a candidate is informative is decided by the power criterion below);
3. after release: a DR4 source within 1″ of the DR3 position (or of the catalogue position if
   no DR3 source), and ≥ 5 Gaia visits in the test window after cleaning.

It is **testable** (enters H1–H3) if, in 1000 simulations from model S at its real DR4 test
epochs and per-visit errors, the fraction with conditional null p < 0.05 is ≥ 0.5.
Testability uses only DR4 timestamps and errors, never the DR4 magnitudes, and is computed
before any score is looked at. Expected numbers on a mock cadence are given in §8.

## 3. Data processing (frozen; `src/lightcurves.py`, `src/gaia.py`)

* CRTS: Catalina Sky Survey (CSS) photometry from the CRTS data-release service (MLS/SSS data used by Graham+2015 are not available from it); MasterID with most epochs within 3″; Magerr > 0. PTF: Mould-R (fid = 2), goodflag = 1,
  every oid within 2″ with ≥ 20 epochs, each with its own mean level (photcalflag not required,
  because mean levels are free). ZTF: zg, catflags = 0, every oid with ≥ 20 epochs, each with its
  own mean level. Gaia is linked to the reference oid (the one with most nights).
* Same-night epochs (< 0.5 d apart) are averaged with inverse-variance weights; night error =
  max(formal, rms/√n). Nights > 5 robust σ from the median are dropped.
* Gaia DR4: G-band field-of-view transits; drop transits flagged as rejected by photometry or
  variability processing, and non-positive or non-finite fluxes; mag = −2.5 log10(flux) + const;
  err = 1.0857 σF/F; time converted to MJD; keep transits in the test window; average transits
  < 1 d apart into visits; drop visits > 5 robust σ from the median. If DR4 column names or
  flags differ from DR3, the closest equivalent is used and the mapping is recorded in an
  amendment **before** scoring.

## 4. Models (frozen; `src/models.py`)

Both models write the discovery-band magnitude as a Gaussian process:

* **D (red noise):** x(t) = μ_survey + DRW, with covariance σ² exp(−|Δt|/τ).
* **S (sinusoid + red noise):** D plus a cos(2πt/P) + b sin(2πt/P), with P fixed at the published
  value and a, b ~ N(0, σ_s²).

Extra white noise j_disc is added to the discovery errors. Hyperparameters (σ, τ, j_disc) are
fitted to the discovery data of each model by MAP and frozen. Priors: τ log-normal with median
300 d (observed frame) and ln-width 1; j_disc half-normal (0.1 mag); σ log-uniform within
bounds. Per-survey mean levels have broad N(0, 10²) mag² priors (they cancel).

The sinusoid coefficients have a **broad, fixed prior σ_s = 1 mag**. The published sinusoid is
taken as given, and its phase and amplitude posterior is set by the discovery data (option A).
σ_s is deliberately not fitted by evidence maximisation. That would apply an Occam penalty that,
for about half of the PTF candidates, removes the sinusoid altogether, i.e. it would re-decide on
the discovery data whether the sinusoid exists, which is exactly the question the Gaia test
answers. The posterior of (a, b) is the frozen phase and amplitude. It is summarised in
`frozen_params.csv` as a semi-amplitude ± sd and the MJD of maximum brightness ± sd.

## 5. Scoring rule (frozen; `src/score.py`)

Gaia magnitudes: y_G = μ₀ + c + s·[x(t) − μ₀] + ε, ε ~ N(0, e² + j²). The nuisances are
identical in both models and marginalised:

| Nuisance | Prior | Method |
|---|---|---|
| c (G minus survey zero point) | N(0, 1.0²) mag | analytic |
| s (G / survey amplitude ratio) | LogNormal(0, 0.35²) | 9-point Gauss–Hermite |
| j (extra Gaia noise) | HalfNormal(0.05) mag | 6-point Gauss–Hermite |

**Score:** ln B = ln p(y_G | D_disc, S) − ln p(y_G | D_disc, D).

**Per-candidate p-value (conditional null):** simulate 1000 Gaia data sets from model D's
predictive distribution at the real DR4 epochs, with nuisances drawn from their priors;
p = (1 + #{ln B_null ≥ ln B_obs}) / 1001. Because both models condition on the real discovery
data, this null is conditional on the data that selected the candidate.

**Power / injection:** 1000 draws from model S's predictive at the same epochs.

Random seed: 20261202, plus a per-candidate offset from SHA-256 of the cand_id.

## 6. Decision rules

* **H1 (primary):** n = number of testable forecast candidates; k = number with p < 0.05.
  Reject H0 if P(X ≥ k) < 0.01 for X ~ Binomial(n, r0_used), where
  r0_used = max(0.05, upper 95% binomial bound on r0). r0 is the false-positive rate measured
  before release in the end-to-end selected-DRW simulation (§7): r0 = 0.0562, r0_used = 0.0596.
* **H2:** survivor ⇔ ln B > 3 **and** Benjamini–Hochberg q < 0.05 over the testable forecast
  candidates. A survivor that also passes H4 is an **ephemeris-specific survivor**. Both tiers are
  reported.
* **H3:** posterior on f with a flat prior from
  L(f) = ∏ᵢ [f·p_inj,i(ln Bᵢ) + (1−f)·p_null,i(ln Bᵢ)], with Gaussian KDE densities from each
  candidate's 1000 null and 1000 injection draws. Report the median and the 95% upper limit.
* **H4 (reported for every survivor; defines the ephemeris-specific tier):** for each H2 survivor, recompute ln B with the forecast sinusoid shifted by 200
  random phases (uniform in 0–2π, seed fixed). It passes if ln B at the published phase exceeds
  95% of the shifted values. Also report ln B with the period at 0.9P and 1.1P.
* **Wording:** survivors are reported as "candidates whose ephemeris predicted DR4", never as
  "confirmed binaries".

## 7. Calibration done before release

`src/simulate_null.py`: for each forecast candidate (template: its discovery cadence, errors,
frozen DRW hyperparameters and published period P), DRW light curves were simulated at the
discovery and mock DR4 epochs. A fake was kept if its red-noise-weighted periodogram power at P,
ΔlnZ(P) = ln Z_S(P) − ln Z_D (a monotone function of the DRW-weighted sinusoid power at P), was at
least the real candidate's. The fake therefore looks at least as periodic at P as the real one.
All hyperparameters were then refitted from scratch, and the fake was scored exactly like a real
candidate (conditional null with 200 draws). Result (200 fakes per template, 13400 fakes in
total): fraction with p < 0.05 = r0 = 0.0562; fraction with ln B > 3 = 0.0065. The DHO
(steeper-spectrum) version gives 0.0506 (sensitivity only).

Why r0 can exceed 0.05: the conditional null treats the frozen hyperparameters as exact. Refitting
them on data that happen to look periodic makes the p-values slightly anti-conservative. Using
r0_used in H1 corrects for this.

## 8. Expected sample and power (mock DR4 cadence)

| Sample | Rows considered | Scored (G<20.7, data OK) | Testable on mock cadence (power ≥ 0.5) | Median power (p<0.05) | Median P(lnB>3 given S) |
|---|---|---|---|---|---|
| Graham2015 | 111 | 75 | 66 | 0.86 | 0.63 |
| Charisi2016 | 50 | 33 | 31 | 0.91 | 0.77 |
| Foustoul2025 | 257 | 85 | 7 | 0.27 | 0.02 |

## 9. Controls and sensitivity analyses (reported, not used for the headline)

1. **Negative control:** periods shuffled among forecast candidates. The H1 count should drop
   to about n·r0.
2. **Positive control:** sinusoids injected (model S draws) at the real DR4 epochs. The recovery
   rate must match §8 within binomial errors; otherwise the discrepancy is reported.
3. **DR4-only interval:** score only epochs after 2017-05-28 (outside DR3).
4. **Unbinned** Gaia transits instead of visits.
5. **Period marginalisation** over ±3σ_P (published σ_P, or 5% when none was published).
6. **Wider amplitude-ratio prior:** LogNormal(0, 0.7²).
7. **Steeper-spectrum null:** DHO (Q = 0.4) instead of DRW in the §7 calibration.
8. **Gap group** (Foustoul+2025): the same analysis, reported separately.

## 10. Exploratory (labelled as such)

Joint CRTS + Gaia + ZTF fits for any survivor; comparison with Foustoul+2025 verdicts; Liu+2019
and Chen+2024 candidates; ZTF-era forecasts.

## 11. Files frozen with this pre-registration

* `prereg.md` (this file)
* `frozen_params.csv`: per candidate, the period, discovery survey and span, test window, model
  D and S hyperparameters, sinusoid semi-amplitude ± sd, MJD of maximum brightness ± sd, and the
  discovery evidence ratio
* `frozen_predictions.csv`: both models' predictive mean and sd every 10 d across each test
  window (discovery band, s = 1, c = 0)
* `power_mock.csv`, `null_sim_summary.csv`
* `candidates_snapshot.csv`: copy of `data/candidates.csv`
* SHA-256 checksums of all of the above in `CHECKSUMS.txt`
