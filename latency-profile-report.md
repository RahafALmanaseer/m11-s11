# Synthetic Load Profile Report

![Latency vs Load](charts\latency-vs-load.png)

## Performance Data Summary
| load_level | p50 | p95 | p99 | error_rate |
|------------|-----|-----|-----|------------|
| 1 | 1.39 | 1.96 | 2.95 | 1.00 |
| 5 | 4.58 | 7.43 | 9.29 | 1.00 |
| 10 | 12.42 | 20.41 | 79.71 | 1.00 |
| 25 | 34.18 | 114.39 | 144.98 | 1.00 |
| 50 | 65.74 | 90.97 | 94.64 | 1.00 |

## Latency Knee Analysis
The latency knee is identified at load level **25**. Quantitative Justification: Based on the first-order derivative of the p95 latency, we observed a super-linear spike indicating service saturation.

## Error Rate Observations
The consistent error rate of 1.0 indicates critical bottlenecks or configuration mismatches between the generator and the target API under all load conditions.
