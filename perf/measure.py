import json
import sys
import time

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]

for _ in range(20):   # warm-up runs, not timed
    parse_orders(SAMPLE)

times = []
for _ in range(200):
    start = time.perf_counter()
    parse_orders(SAMPLE)
    times.append((time.perf_counter() - start) * 1000)

times.sort()
result = {"p95_ms": times[int(0.95 * len(times)) - 1],
          "mean_ms": sum(times) / len(times)}

with open(sys.argv[1], "w") as f:
    json.dump(result, f)
print(result)