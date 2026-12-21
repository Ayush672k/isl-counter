# Demo data-use record · 21 Dec 2026, 14:10 IST

**Recorded by:** `demo-lead` (orchestrator), before any dataset fetch.
**Dataset:** `ISL500/ISL-DATA` on Hugging Face, revision pinned to
`bf1fc5a65ce5ccccdd25eba01f55558db2ccbf32` (README: research/academic use; not a blanket
redistribution licence).

## Scope recorded for tonight's closed academic demo

- Local CPU training of the `hands-v1` centroid classifier on the staged subset.
- Local storage under `data/demo/` (gitignored, no uploads, no commits of landmark files).
- Projected 2D landmark replay (canvas animation / static frame) of **dev** takes inside the
  local demo UI, for the offline academic demonstration on 21 Dec 2026.
- No RGB video is stored or shown. No raw dataset redistribution. Comparison split
  (User013–015) is sealed from fitting and example selection; only the build script scores it once.

## Boundaries

- This is the project's stated closed-academic-use boundary per `docs/demo/DESIGN.md:96–99`,
  not a legal licence determination.
- If display clearance is not accepted, suppress geometry (hide canvas, captions/typed only)
  and mark recognition incomplete.
- If use clearance is not accepted, manual/caption mode only and mark recognition incomplete.
- Attribution shown in UI/evidence: ISL500/ISL-DATA, Hugging Face, revision `bf1fc5a…`.
- `.gitignore` now excludes `data/demo/` and `*.npz` (added before the first fetch).
