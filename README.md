# gaia-dr4-periodic-quasars

A pre-registered blind test: do published binary-black-hole ephemerides for periodic quasars predict Gaia DR4 (2014–2020) light curves better than red noise?

📄 **Read the research proposal:** [PROPOSAL.md](PROPOSAL.md) · **Tasks:** [TASKS.md](TASKS.md)

Pre-registration: commit `8bda248` (tag `prereg-v1`), made on 6 Dec 2026, four days after the Gaia DR4 release (2 Dec 2026) and before any DR4 access. The frozen predictions and code were public from 28 Nov 2026 (commit `c5e8378`).

## Plan

Candidate ephemerides (CRTS/PTF/ZTF) → pre-Gaia DRW and sinusoid fits → **pre-registration commit** → Gaia DR4 epoch photometry → Bayes factors vs DRW null → RNAAS

## Status

Finished (Dec 2026). In the main sample, 4 of 61 testable candidates reached p < 0.05, where 3.6 are expected by chance, so the published periods did not improve predictions over red noise.

Paper: *Can Published Quasar Cycles Predict Later Changes in Brightness? A Pre-registered Test with Gaia DR4* ([PDF](paper/main.pdf), [Zenodo](https://doi.org/10.5281/zenodo.25487736)).

**Author contributions and AI disclosure**

Berkh Jadamba selected the research question and methodology, directed the computational investigation, interpreted the findings, prepared the initial rough draft, and reviewed the manuscript. Claude (Anthropic) implemented and debugged the analysis scripts and assisted with sample selection and reporting decisions. Claude wrote the first full manuscript following the initial rough draft. Claude and ChatGPT (OpenAI) assisted with revising and preparing the manuscript. ChatGPT wrote the explanation of the method choice. The author takes full responsibility for the research and its conclusions.

## Data credit

ESA Gaia DR4 (Gaia Collaboration); CRTS; ZTF (IRSA).
