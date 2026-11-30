# retryguard

`retryguard` is a tiny offline CLI for a developer about to add retry logic to a script or client. It answers: **how long would these retries wait, and am I retrying something risky?**

It never makes network calls and only emits JSON.

## Demo

```sh
python tool.py --attempts 4 --base 0.25 --factor 2 --cap 1 --jitter full --seed 7 --method POST
```

The output includes bounded retry delays, cumulative wait time, the exact parameters used, and a warning because `POST` is not generally safe to retry unless the operation is idempotent.

## Metrics shown

- `delay_seconds`: simulated wait before each retry
- `max_delay_seconds`: exponential backoff after applying the cap
- `elapsed_seconds`: cumulative wait through that retry
- `total_wait_seconds`: final cumulative wait
- `warnings`: unsafe retry and reproducibility notes

## Tradeoffs

- Supports one jitter strategy: `full`, uniformly from `0..bounded_delay`.
- Seeded jitter is deterministic for regression tests and demos.
- The method safety warning is conservative; only the caller knows whether an operation is truly idempotent.
- `--factor` must be at least `1`, so schedules never shrink by accident.

## Non-goals

- No HTTP client, scheduler, sleeping, file writes, or real side effects.
- No policy engine for every protocol or status code.

## AI assistance and limitations

This version was generated with AI assistance. Review the code before relying on it. The simulator is useful for planning retry timing, not for proving that a real system is safe to retry.
