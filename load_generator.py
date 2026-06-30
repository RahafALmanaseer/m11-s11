"""Synthetic load generator for the M11-instrumented `api`.

Ramps concurrent requests across a sequence of load levels, captures per-level
latency samples, and queries `/metrics` for error counts. Writes a structured
results JSON consumable by `report_writer.py`.
"""

from __future__ import annotations

import argparse
import asyncio
import json
import statistics
import time
from dataclasses import asdict, dataclass
from typing import Iterable

import httpx

@dataclass
class LoadLevelResult:
    """Per-load-level summary of one ramp step."""
    load_level: int
    requests_attempted: int
    p50_ms: float
    p95_ms: float
    p99_ms: float
    error_rate: float

def percentile(samples: list[float], q: float) -> float:
    """Return the q-th percentile (q in [0, 100]) of a samples list.
    
    Using statistics.quantiles with method='inclusive' provides a robust
    interpolation for latency distributions as per standard performance testing.
    """
    if not samples:
        return 0.0
    if len(samples) == 1:
        return samples[0]
    
    # statistics.quantiles returns cut points, so we map q (0-100) to indices
    # We use n=100 for percentile calculation
    quantiles = statistics.quantiles(samples, n=100, method='inclusive')
    # Clamp index between 0 and 98
    idx = max(0, min(int(q) - 1, 98))
    return float(quantiles[idx])

async def run_one_request(client: httpx.AsyncClient, base_url: str) -> tuple[float, bool]:
    """Issue one POST to {base_url}/predict and return (latency_ms, was_error)."""
    start_time = time.perf_counter()
    try:
        # Sending a dummy payload as required by typical API fixtures
        response = await client.post(f"{base_url}/predict", json={"input": "test_load"})
        latency_ms = (time.perf_counter() - start_time) * 1000
        # Consider any non-2xx status code as an error
        return latency_ms, not response.is_success
    except (httpx.RequestError, httpx.TimeoutException):
        latency_ms = (time.perf_counter() - start_time) * 1000
        return latency_ms, True

async def run_level(
    base_url: str,
    concurrency: int,
    requests_per_level: int,
) -> LoadLevelResult:
    """Drive requests_per_level requests at concurrency in-flight."""
    semaphore = asyncio.Semaphore(concurrency)
    latencies = []
    errors = 0

    async def worker(client: httpx.AsyncClient):
        nonlocal errors
        async with semaphore:
            latency, was_error = await run_one_request(client, base_url)
            latencies.append(latency)
            if was_error:
                errors += 1

    async with httpx.AsyncClient(base_url=base_url, timeout=5.0) as client:
        tasks = [worker(client) for _ in range(requests_per_level)]
        await asyncio.gather(*tasks)

    return LoadLevelResult(
        load_level=concurrency,
        requests_attempted=requests_per_level,
        p50_ms=percentile(latencies, 50),
        p95_ms=percentile(latencies, 95),
        p99_ms=percentile(latencies, 99),
        error_rate=errors / requests_per_level
    )

async def run_load_profile(
    base_url: str,
    load_levels: Iterable[int],
    requests_per_level: int,
) -> list[LoadLevelResult]:
    """Run each load level in sequence and return the aggregated results."""
    results = []
    for level in load_levels:
        print(f"Profiling level: {level} concurrent requests...")
        result = await run_level(base_url, level, requests_per_level)
        results.append(result)
    return results

def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="M11 Stretch-Tue load generator")
    p.add_argument("--base-url", required=True, help="Target API base URL")
    p.add_argument(
        "--load-levels",
        default="1,5,10,25,50",
        help="Comma-separated concurrency levels to ramp through",
    )
    p.add_argument("--requests-per-level", type=int, default=100)
    p.add_argument("--output", default="latency_results.json")
    return p.parse_args()

def main() -> None:
    args = parse_args()
    levels = [int(x) for x in args.load_levels.split(",")]
    results = asyncio.run(
        run_load_profile(args.base_url, levels, args.requests_per_level)
    )
    with open(args.output, "w") as f:
        json.dump({"results": [asdict(r) for r in results]}, f, indent=2)
    print(f"Wrote {args.output} ({len(results)} levels)")

if __name__ == "__main__":
    main()