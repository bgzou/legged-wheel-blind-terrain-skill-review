# Wheeled quadruped · blind terrain · external review bundle

This repository is a **living evidence bundle** for one project: a 26 kg wheeled quadruped
(12 leg joints + 4 driven wheels) trained end-to-end for blind multi-terrain locomotion.
It exists so an external reviewer (a web LLM) can judge our *current blocker* from raw evidence,
not from a summary.

## Rounds

| round | question asked | content |
|---|---|---|
| **round 2** | Why does the policy walk flat/rough well (48/48, 47/48) but score 0/48 on boxes and 0/48 uphill? | [`round2/`](round2/) — task book, 26-term reward source, six-run ledger, held-out evaluations, offline leg-lift diagnostics, full training scalars |

**Latest round = `round2/`.** Start at [`round2/00_READ_ME_FIRST.md`](round2/00_READ_ME_FIRST.md),
then [`round2/PROMPT_TO_COPY.txt`](round2/PROMPT_TO_COPY.txt) (paste-ready prompt).

## Conventions

- Each debugging round adds **one directory** (`round3/`, `round4/`, …); earlier rounds are frozen.
- Every round carries its own `MANIFEST.csv` and `SHA256SUMS.txt`.
- Evidence is labelled `fact / measured / inferred / unverified`; see each round's evidence map.
- No credentials, no checkpoints, no raw factory logs. Numbers quoted are traceable to files here.

See [`README_REPO_STRUCTURE.md`](README_REPO_STRUCTURE.md) for the full convention.
