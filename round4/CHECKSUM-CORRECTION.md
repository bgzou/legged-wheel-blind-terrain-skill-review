# Checksum metadata correction · 2026-12-12

The first ROUND4 publication (7bb0412c77549cdb43262877baabb1bb68e33a03) excluded both root and nested checksum filenames when generating the root manifest. The nested assets/SHA256SUMS.txt must also be listed.

Only build_bundle.py, root MANIFEST.csv and root SHA256SUMS.txt are corrected; this note is added. All experiment data, source snapshots, plots and ROUND2 bytes remain unchanged. Git parent history is retained. The publisher's repair option only permits these three metadata paths, never experiment-data edits or ROUND2 changes.
