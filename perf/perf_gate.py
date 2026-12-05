import json
import sys

LIMITS = {"p95_ms": 0.10, "mean_ms": 0.20}   # 10% and 20%


def load(path):
    with open(path) as f:
        return json.load(f)


baseline = load("perf/baseline.json")
current = load("perf/current.json")
failed = False

for metric, limit in LIMITS.items():
    old, new = baseline[metric], current[metric]
    change = (new - old) / old
    print(f"{metric}: baseline={old:.3f} current={new:.3f} "
          f"change={change:+.1%} (limit +{limit:.0%})")
    if change > limit:
        print(f"FAIL: {metric} is too slow")
        failed = True

if failed:
    sys.exit(1)
print("Performance OK")