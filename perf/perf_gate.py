import json
import os
import sys

# metric: (environment variable, default limit)
LIMITS = {"p95_ms": ("P95_LIMIT", 0.10),
          "p99_ms": ("P99_LIMIT", 0.20),
          "peak_kb": ("MEM_LIMIT", 0.15)}


def load(path):
    with open(path) as f:
        return json.load(f)


baseline = load("perf/baseline.json")
current = load("perf/current.json")
failed = False

for metric, (variable, default) in LIMITS.items():
    limit = float(os.environ.get(variable) or default)
    old, new = baseline[metric], current[metric]
    change = (new - old) / old
    status = "FAIL" if change > limit else "ok"
    failed = failed or change > limit
    print(f"{status}: {metric} baseline={old:.3f} current={new:.3f} "
          f"change={change:+.1%} (limit +{limit:.0%})")

if failed:
    sys.exit(1)
print("Performance OK")