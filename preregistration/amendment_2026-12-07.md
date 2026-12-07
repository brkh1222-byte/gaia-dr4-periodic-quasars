# Amendment 1 (7 December 2026): Gaia DR4 data format

**Status: approved by the researcher on 7 December 2026 and in force from the commit that adds
this file. Written and committed before any DR4 epoch photometry of any candidate was
downloaded or looked at.** Everything below was decided from the official DR4
documentation and from the epoch file of one bright star that is not a candidate
(Gaia DR4 3119477181361693696, more than 60 arcsec from every candidate).

The pre-registration (commit `8bda248`) says, in the Gaia DR4 data rules: "If DR4 column names
or flags differ from DR3, the closest equivalent is used and the mapping is recorded in an
amendment before scoring." This is that amendment. No code under `src/` is changed.

## A. What is as expected (no change)

* Source table: `gaiadr4.gaia_source`, with `source_id`, `ra`, `dec`, `phot_g_mean_mag`.
* DataLink: `data_release = 'Gaia DR4'`, `retrieval_type = 'EPOCH_PHOTOMETRY'`,
  `data_structure = 'DATAMODEL_STANDARD'`, field-of-view-transit level.

## B. Operational changes (they do not change any number)

1. **Batch size 50.** The archive allows 50 sources per DataLink call for anonymous users, so
   `src/gaia_epochs.py` is run with `--batch 50` instead of the default 200.
2. **Retries.** The archive was overloaded after the release (HTTP 503). `scripts/dr4_fetch.sh`
   reruns the frozen scripts until they complete. `src/gaia_xmatch.py` writes all candidates in
   one pass and cannot resume, so when different passes fail on different candidates, the
   per-candidate rows of the passes are merged (a row with status `ok` or `no_source` replaces
   `query_failed`). The query for a candidate is the same in every pass.

## C. Column mapping (closest equivalent)

DR4 epoch photometry is one row per field-of-view transit with separate columns per band.

| Frozen code expects | DR4 column | Note |
|---|---|---|
| `g_transit_time` | `g_obs_time` | same definition: barycentric JD (TCB) − 2455197.5, days |
| `g_transit_flux` | `g_flux` | e⁻/s, mean of the AF CCD fluxes of the transit |
| `g_transit_flux_error` | `g_flux_error` | e⁻/s; see E |
| `rejected_by_photometry`, `rejected_by_variability` | none | see D |

The mapping is applied by `scripts/dr4_adapt.py`, which reads the downloaded files and writes
files with the names the frozen code expects. The downloaded files are kept unchanged in
`data/gaia_epochs_dr4raw/`.

## D. Rejected transits

DR4 has no per-transit flag for rejection by photometry or by variability processing. The DR4
data model states that field-of-view photometry uses all calibrated CCD data, and that
`g_n_obs = 0` means every AF flux of the transit was discarded.

**Primary rule:** drop transits with `g_n_obs = 0` or with missing, non-finite or non-positive
`g_flux` or `g_flux_error`. No other flag cut. The pre-registered 5 robust σ clip on visits is
unchanged and still removes isolated bad points.

## E. Flux errors

The DR4 known-issues page (published on release day) states that the errors of the epoch
photometry need renormalising, and DPAC publishes the coefficients ("Gaia DR4 coefficients
for photometric error renormalization", file `AdditionalErrorsGfov.csv` for field-of-view G
transits; copied unchanged to `preregistration/dr4_AdditionalErrorsGfov.csv`): an additional
flux error per magnitude bin, added in quadrature.

**Primary rule:** σ² = `g_flux_error`² + A(G)², where A is linearly interpolated in the
transit's `g_mag` between bin centres and held constant beyond the first and last bin.
The addition is small for these objects (about 2 to 3.5 e⁻/s at G = 19 to 20.5).

## F. One added sensitivity analysis

**`rawerr`:** the primary analysis repeated with `g_flux_error` as published (E not applied).
It is reported next to the five pre-registered sensitivity analyses and cannot change the
verdict on H1.

## G. Unchanged

Hypotheses, samples, frozen parameters and predictions, the scoring rule, thresholds, the
visit binning, the test window and the five pre-registered sensitivity analyses.
