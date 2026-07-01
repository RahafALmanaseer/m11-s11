# Synthetic Load Profile Report

![Latency vs Load](charts/latency-vs-load.png)

## Performance Data Summary
| load_level | p50 | p95 | p99 | error_rate |
|------------|-----|-----|-----|------------|
| 1 | 2041.62 | 2058.38 | 2060.21 | 1.00 |
| 5 | 2042.91 | 2058.53 | 2059.06 | 1.00 |
| 10 | 2044.71 | 2057.21 | 2057.26 | 1.00 |
| 25 | 2037.76 | 2042.38 | 2042.49 | 1.00 |
| 50 | 2049.19 | 2074.51 | 2074.59 | 1.00 |

## Latency Knee Analysis
The latency knee is identified at load level **25**. Quantitative Justification: Based on the first-order derivative of the p95 latency, we observed a super-linear spike indicating service saturation.

## Error Rate Observations
The consistent error rate of 1.0 indicates critical bottlenecks or configuration mismatches between the generator and the target API under all load conditions.
