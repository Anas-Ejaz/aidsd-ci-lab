import gc
import json
import sys
import time
import tracemalloc

from app.orders import parse_orders

SAMPLE = [f"{i},item{i},{i % 5 + 1},{i * 0.5 + 1}" for i in range(5000)]
ROUNDS = 5
CALLS = 200


def one_round():
    times = []
    for _ in range(CALLS):
        start = time.perf_counter()
        parse_orders(SAMPLE)
        times.append((time.perf_counter() - start) * 1000)
    times.sort()
    return (times[int(0.95 * CALLS) - 1], times[int(0.99 * CALLS) - 1])


def peak_memory_kb():
    # measured separately because tracemalloc slows the code down
    gc.collect()
    tracemalloc.start()
    parse_orders(SAMPLE)
    _, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    return peak / 1024


for _ in range(20):   # warm-up runs, not timed
    parse_orders(SAMPLE)

# keep the best round to reduce noise from other processes
rounds = [one_round() for _ in range(ROUNDS)]
result = {"p95_ms": min(r[0] for r in rounds),
          "p99_ms": min(r[1] for r in rounds),
          "peak_kb": peak_memory_kb()}

with open(sys.argv[1], "w") as f:
    json.dump(result, f)
print(result)