import numpy as np
import pandas as pd

rng = np.random.default_rng(42)
n = 600
df = pd.DataFrame({
    "files_changed": rng.integers(1, 40, n),
    "lines_changed": rng.integers(5, 1500, n),
    "deps_updated": rng.integers(0, 8, n),
})

# failure score grows with every feature, plus a little noise
score = (0.04 * df["files_changed"] + 0.0015 * df["lines_changed"]
         + 0.25 * df["deps_updated"] - 3.2 + rng.normal(0, 0.3, n))
probability = 1 / (1 + np.exp(-score))
df["failed"] = (rng.random(n) < probability).astype(int)
df.to_csv("ml/build_history.csv", index=False)

# test re-runs: 0.0 = stable, higher = flaky
chances = {"test_parse": 0.0, "test_total": 0.0, "test_login": 0.40,
           "test_network": 0.45, "test_cache": 0.30}
rows = []
for test, chance in chances.items():
    for run in range(1, 21):
        result = "fail" if rng.random() < chance else "pass"
        rows.append({"test": test, "run": run, "result": result})
pd.DataFrame(rows).to_csv("ml/test_runs.csv", index=False)