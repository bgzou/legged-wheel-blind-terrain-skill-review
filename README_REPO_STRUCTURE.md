# Repository structure (one public repo, many rounds)

**Rule: never create a second repository for the same project.** Every debugging round adds one
directory here. The public URL stays stable, which keeps the reviewer's context, the paste-ready
prompt and the archived answers all pointing at the same place.

```
<repo>/
├── README.md                    landing page (which round is latest)
├── 00_READ_ME_FIRST.md          pointer kept for old links
├── PROMPT_TO_COPY.txt           pointer to the latest round's prompt
├── README_REPO_STRUCTURE.md     this file
├── round2/                      frozen evidence for round 2
│   ├── 00_READ_ME_FIRST.md
│   ├── 01_PROMPT_FOR_GPT.md
│   ├── 02_CONTEXT_BRIEF.md
│   ├── 03_EVIDENCE_MAP.md
│   ├── 04_OPEN_QUESTIONS.md
│   ├── 05_GLOSSARY.md
│   ├── PROMPT_TO_COPY.txt
│   ├── assets/                  (urdf, source, eval summaries, diagnostics, curves)
│   └── MANIFEST.csv / SHA256SUMS.txt
└── roundN/                      (future) same layout, only *new* evidence
```

## Adding a round

1. `mkdir roundN`; write `00_READ_ME_FIRST.md`, `01_PROMPT_FOR_GPT.md`, `02_CONTEXT_BRIEF.md`,
   `03_EVIDENCE_MAP.md`, `04_OPEN_QUESTIONS.md`, `PROMPT_TO_COPY.txt`.
2. `assets/` gets **only what is new in this round**. Reference older evidence with
   `../round2/assets/...` instead of copying it.
3. Regenerate `roundN/MANIFEST.csv` + `roundN/SHA256SUMS.txt` (excluding themselves); check 0 broken links.
4. Update the root `README.md` table and the root `PROMPT_TO_COPY.txt` pointer.
5. Push (see `skills/web-gpt-handover/PROJECT-ADDENDUM.md` for the API-based push used on this
   workstation, where `github.com:443` is blocked).

## What must never be uploaded

- raw factory logs (`low_*.log`, 636 MB), checkpoints (`*.pt`), trajectory archives (`*.npz`),
  credentials, internal host files;
- anything that is not needed to judge the current question. Derived statistics, plots, JSON/CSV
  summaries and source code are fine.
