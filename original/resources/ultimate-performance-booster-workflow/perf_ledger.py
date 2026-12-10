#!/usr/bin/env python3
"""Stdlib-only performance benchmark & before/after diff ledger.

Usage:
  python perf_ledger.py bench --cmd "node bench.js" --warmup 3 --runs 10 --out baseline.json
  python perf_ledger.py compare --before baseline.json --after after.json --min-gain-pct 5.0
"""
import argparse
import json
import math
import statistics
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


def percentile(sorted_vals, pct):
    if not sorted_vals:
        return 0.0
    k = (len(sorted_vals) - 1) * (pct / 100.0)
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    return sorted_vals[f] + (sorted_vals[c] - sorted_vals[f]) * (k - f)


def run_bench(args):
    for _ in range(args.warmup):
        res = subprocess.run(args.cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if res.returncode != 0:
            print(f"Warmup failed with exit code {res.returncode}", file=sys.stderr)
            return res.returncode

    samples_ms = []
    for _ in range(args.runs):
        t0 = time.perf_counter()
        res = subprocess.run(args.cmd, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        dt_ms = (time.perf_counter() - t0) * 1000.0
        if res.returncode != 0:
            print(f"Measured run failed with exit code {res.returncode}", file=sys.stderr)
            return res.returncode
        samples_ms.append(round(dt_ms, 3))

    s = sorted(samples_ms)
    mean_ms = statistics.mean(s)
    stddev_ms = statistics.stdev(s) if len(s) > 1 else 0.0
    record = {
        "observed_at": datetime.now(timezone.utc).isoformat(),
        "cmd": args.cmd,
        "warmup": args.warmup,
        "runs": args.runs,
        "min_ms": round(s[0], 3),
        "p50_ms": round(percentile(s, 50), 3),
        "p95_ms": round(percentile(s, 95), 3),
        "p99_ms": round(percentile(s, 99), 3),
        "mean_ms": round(mean_ms, 3),
        "stddev_ms": round(stddev_ms, 3),
        "cv_pct": round((stddev_ms / mean_ms * 100.0) if mean_ms else 0.0, 2),
        "samples_ms": samples_ms,
    }
    Path(args.out).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in record.items() if k != "samples_ms"}, indent=2))
    return 0


def run_compare(args):
    before = json.loads(Path(args.before).read_text(encoding="utf-8"))
    after = json.loads(Path(args.after).read_text(encoding="utf-8"))

    b50, a50 = before["p50_ms"], after["p50_ms"]
    b95, a95 = before["p95_ms"], after["p95_ms"]
    gain50_pct = ((b50 - a50) / b50 * 100.0) if b50 else 0.0
    gain95_pct = ((b95 - a95) / b95 * 100.0) if b95 else 0.0
    noise_ms = math.hypot(before["stddev_ms"], after["stddev_ms"])
    abs_gain50 = b50 - a50

    if gain50_pct < -args.min_gain_pct:
        verdict, code = "REGRESSED", 1
    elif gain50_pct >= args.min_gain_pct and abs_gain50 > noise_ms:
        verdict, code = "IMPROVED", 0
    else:
        verdict, code = "NOISY_OR_NEUTRAL", 2

    print("| Metric | Baseline | After | Delta |")
    print("| :--- | :--- | :--- | :--- |")
    print(f"| p50 | {b50:.2f} ms | {a50:.2f} ms | {gain50_pct:+.2f}% ({-abs_gain50:+.2f} ms) |")
    print(f"| p95 | {b95:.2f} ms | {a95:.2f} ms | {gain95_pct:+.2f}% ({a95 - b95:+.2f} ms) |")
    print(f"| stddev | {before['stddev_ms']:.2f} ms | {after['stddev_ms']:.2f} ms | noise floor: {noise_ms:.2f} ms |")
    print(f"\nVerdict: **{verdict}** (threshold: >= {args.min_gain_pct:.1f}% and > 1σ noise floor)")
    return code


def main():
    parser = argparse.ArgumentParser(description="Performance benchmark & diff ledger")
    sub = parser.add_subparsers(dest="action", required=True)

    b = sub.add_parser("bench", help="Run warmup + measured iterations and save JSON")
    b.add_argument("--cmd", required=True)
    b.add_argument("--warmup", type=int, default=3)
    b.add_argument("--runs", type=int, default=10)
    b.add_argument("--out", required=True)

    c = sub.add_parser("compare", help="Compare baseline and after JSON files")
    c.add_argument("--before", required=True)
    c.add_argument("--after", required=True)
    c.add_argument("--min-gain-pct", type=float, default=5.0)

    args = parser.parse_args()
    return run_bench(args) if args.action == "bench" else run_compare(args)


if __name__ == "__main__":
    sys.exit(main())
