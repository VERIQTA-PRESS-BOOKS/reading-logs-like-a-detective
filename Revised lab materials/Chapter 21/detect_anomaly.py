
from statistics import median


baseline = [
    8, 10, 9, 11, 10,
    12, 9, 10, 11, 10,
]

observed = 120

center = median(baseline)

mad = median(
    abs(value - center)
    for value in baseline
)

if mad == 0:
    print(
        "MAD is zero; use an explicitly "
        "defined alternative detection rule."
    )
else:
    score = (
        0.6745 * (observed - center) / mad
    )

    print(f"Baseline median: {center}")
    print(f"Median absolute deviation: {mad}")
    print(f"Observed value: {observed}")
    print(f"Modified Z-score: {score:.2f}")
    print(f"Anomaly candidate: {abs(score) > 3.5}")
