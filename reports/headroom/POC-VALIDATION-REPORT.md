# Headroom PoC — Validation Guide & Report (C-10)

**Scope:** validation only. No change was made to the PoC implementation (`scripts/headroom_poc.py`).

## Pending PoC identification

`.backlog/ASSIGNMENTS.md` does **not exist** in this repository (no `.backlog/` folder), so the pending PoC could not be read from it.
The only PoC with a runnable entry point in the repo is the Headroom token-compression PoC, so that is the one validated here.
Treat this as an assumption to be confirmed by the card owner.

- Entry point: `reports/headroom/scripts/headroom_poc.py`
- Test data: `reports/headroom/test-data/test-schema-full.json` (small), `reports/headroom/test-data/test-schema-large.json` (large)

## Prerequisites and inputs

- Python 3.11 (observed: 3.11.2), run from the repository root.
- `pytest` (and `pyyaml`) for the suite: `pip install pytest pyyaml`.
- The `headroom` package (`pip install headroom-ai`) is **not** installed and not required: the script falls back to a mock estimator.
- Inputs used: `--input reports/headroom/test-data/test-schema-full.json --agent data-architect`, and the large file with the same agent.
- Output was written to `/tmp` / pytest temp dirs, so the versioned files in `reports/headroom/results/` were not touched.

## Command executed

Validation command:

```bash
python reports/headroom/scripts/headroom_poc.py \
  --input reports/headroom/test-data/test-schema-full.json \
  --agent data-architect --output /tmp/poc-full.json
```

Suite command:

```bash
python -m pytest src/shared/tests/test_headroom_poc.py -q
```

## Observed result

| Run | Exit code | Observed |
|-----|-----------|----------|
| Small input (`test-schema-full.json`) | 0 | Report printed; method `MOCK_ESTIMATE (Headroom not installed)`; JSON saved |
| Large input (`test-schema-large.json`) | 0 | Report printed; method `MOCK_ESTIMATE (Headroom not installed)`; JSON saved |
| Missing input file | 1 | `File not found` |
| Non-JSON input file | 1 | `Invalid JSON` |
| Missing `--input` | 2 | argparse usage error |

The estimator's token numbers are derived from a fixed ratio per data shape and `len(json)//4`; they are not a measurement of Headroom.

## Metrics status

| Metric | Value | Evidence |
|--------|-------|----------|
| Real Headroom compression ratio | NOT_RUN | `headroom` package not installed; only the mock estimator ran |
| Real tokens saved | NOT_RUN | same as above |
| Cost / annual savings (USD) | NOT_RUN | depends on real compression; `--annualize` was not executed |
| Latency | NOT_RUN | the script does not measure latency; no timing was observed |
| Multi-handoff cascade compression | NOT_RUN | the script has no cascade mode |

Figures in older docs (e.g. "50% compression", "87.5% cascade", "<100ms") come from earlier mock runs or were not reproduced by this validation; they are not confirmed here.

## Limitations

- `.backlog/ASSIGNMENTS.md` is absent; the PoC choice is inferred.
- Only the mock path was exercised; the real `headroom.compress` path has no execution evidence.
- The real path truncates input to 5000 characters and reads `result.get(...)`, which was not verified against the actual Headroom API.
- The runner prints a "Next Steps" GO/NO-GO hint that is based on the estimate and should not be used as a decision.
- Pre-existing note: the report text shows the warning icon twice and refers to `reports/HEADROOM-INTEGRATION-STRATEGY.md`, a path that does not exist (the file is under `reports/headroom/docs/`). Not changed (out of scope).
- Tests live in `src/shared/tests/test_headroom_poc.py` so they run with the existing governance suite.
