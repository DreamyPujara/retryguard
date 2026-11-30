#!/usr/bin/env python3
"""Offline retry schedule simulator.

Generates bounded exponential backoff delays with optional seeded jitter.
Never performs network calls or real side effects.
"""
import argparse
import json
import random
import sys

SAFE_METHODS = {"GET", "HEAD", "PUT", "DELETE", "OPTIONS", "TRACE"}


def positive_int(value):
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def positive_float(value):
    number = float(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be greater than 0")
    return number


def backoff_factor(value):
    number = positive_float(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return number


def build_schedule(attempts, base, factor, cap, jitter="none", seed=None):
    """Return retry delay records; attempt 1 is the first retry delay."""
    if attempts < 1 or base <= 0 or cap <= 0 or factor < 1:
        raise ValueError("attempts, base and cap must be positive; factor must be at least 1")
    rng = random.Random(seed)
    rows = []
    elapsed = 0.0
    for attempt in range(1, attempts + 1):
        bounded = min(cap, base * (factor ** (attempt - 1)))
        delay = rng.uniform(0, bounded) if jitter == "full" else bounded
        elapsed += delay
        rows.append({
            "retry": attempt,
            "max_delay_seconds": round(bounded, 6),
            "delay_seconds": round(delay, 6),
            "elapsed_seconds": round(elapsed, 6),
        })
    return rows


def warnings_for(method, jitter, seed):
    warnings = []
    method = method.upper()
    if method not in SAFE_METHODS:
        warnings.append(
            f"{method} is not generally safe to retry unless the operation is idempotent."
        )
    if jitter != "none" and seed is None:
        warnings.append("Unseeded jitter is not reproducible; pass --seed for stable output.")
    return warnings


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Simulate retry delays offline as JSON.")
    parser.add_argument("--attempts", type=positive_int, default=4,
                        help="number of retry delays to simulate")
    parser.add_argument("--base", type=positive_float, default=0.5,
                        help="first retry delay before bounding")
    parser.add_argument("--factor", type=backoff_factor, default=2.0,
                        help="exponential multiplier; must be at least 1")
    parser.add_argument("--cap", type=positive_float, default=8.0,
                        help="maximum delay per retry")
    parser.add_argument("--jitter", choices=("none", "full"), default="none",
                        help="full jitter chooses uniformly from 0..bounded delay")
    parser.add_argument("--seed", type=int, default=None,
                        help="seed for reproducible jitter")
    parser.add_argument("--method", default="GET",
                        help="HTTP-like method name used only for retry safety warnings")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(sys.argv[1:] if argv is None else argv)
    schedule = build_schedule(
        args.attempts, args.base, args.factor, args.cap, args.jitter, args.seed
    )
    doc = {
        "offline": True,
        "method": args.method.upper(),
        "parameters": {
            "attempts": args.attempts,
            "base": args.base,
            "factor": args.factor,
            "cap": args.cap,
            "jitter": args.jitter,
            "seed": args.seed,
        },
        "warnings": warnings_for(args.method, args.jitter, args.seed),
        "schedule": schedule,
        "total_wait_seconds": round(schedule[-1]["elapsed_seconds"], 6),
    }
    print(json.dumps(doc, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
