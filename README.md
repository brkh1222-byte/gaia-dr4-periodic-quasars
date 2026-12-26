# gaia-dr4-periodic-quasars

A pre-registered blind test: do published binary-black-hole ephemerides for periodic quasars predict Gaia DR4 (2014–2020) light curves better than red noise?

📄 **Read the research proposal:** [PROPOSAL.md](PROPOSAL.md) · **Tasks:** [TASKS.md](TASKS.md)

Pre-registration: commit `8bda248` (tag `prereg-v1`), made on 6 Dec 2026, four days after the Gaia DR4 release (2 Dec 2026) and before any DR4 access. The frozen predictions and code were public from 28 Nov 2026 (commit `c5e8378`).

## Plan

Candidate ephemerides (CRTS/PTF/ZTF) → pre-Gaia DRW and sinusoid fits → **pre-registration commit** → Gaia DR4 epoch photometry → Bayes factors vs DRW null → RNAAS

## Status

Finished (Dec 2026). In the main sample, 4 of 61 testable candidates reached p < 0.05, where 3.6 are expected by chance, so the published periods did not improve predictions over red noise.

Paper: *Can Published Quasar Cycles Predict Later Changes in Brightness? A Pre-registered Test with Gaia DR4* ([PDF](paper/main.pdf), [Zenodo](https://doi.org/10.5281/zenodo.25487736)). Claude (Anthropic) wrote the analysis scripts and drafted the original text; ChatGPT (OpenAI) helped simplify the wording of the current version.

## Data credit

ESA Gaia DR4 (Gaia Collaboration); CRTS; ZTF (IRSA).
