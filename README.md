# Pillar 22 — Five-Track Unified DreamNet Kernel

Stdlib-only kernel: Mahadev commit-before-challenge, e-BH FDR selection,
CoMo zero-replay credit, Concordia dual-clock verification, Ames CBF mesh
safety filter, and burn-order job scheduling.

**Status: PROPOSED — staging only.** Evidence level: v2.1 is an author
revision, checker-executed **10/10 OK** in the Cycle 23 check (the v2
malformed-port crash — K07/K08 — is closed at code level; K04/K01/K05 fixes
intact). **Thread D's adversarial re-probe of v2.1 is still owed** — the
kernel does not govern live dispatch until that lands.

## Files

| File | What | Graded SHA-256 |
|---|---|---|
| `dreamnet_five_track_kernel_v2_1.py` | Kernel v2.1 (head) | `b6462d0f…` ✓ matches record |
| `test_dreamnet_five_track_kernel_v2_1.py` | Unit suite | `36b2f0b9…` ✓ matches record |
| `history/dreamnet_five_track_kernel.py` | v1 kernel | `f6955de4…` ✓ matches Cycle 20 check record |
| `history/test_dreamnet_five_track_kernel.py` | v1 tests | no hash was recorded at grade time |
| `history/dreamnet_five_track_kernel_v2.py` + tests | v2 kernel | no hash was recorded at grade time |

## Run the tests

```bash
python3 -m unittest test_dreamnet_five_track_kernel_v2_1 -v
```

> **License: PROPOSED.** The `LICENSE` file in this repo is MIT, staged
> 2026-12-29. It is **not decided** — Brandon ratifies the license at publish
> time. Do not treat this staging copy as a published grant.

## Provenance

Staged locally 2026-12-29 from the graded DreamNet thread artifacts of
2026-12-30 (Cycles 20–26). Code was extracted from the markdown drops exactly
as graded; every file whose graded SHA-256 was on record reproduces that hash
byte-for-byte (see the staging packet). The source drops in
`~/workspace/dreamnet/dropbox-check-20261229/` remain the graded record.
This repo is a local staging extraction — **not published, no remote**.
