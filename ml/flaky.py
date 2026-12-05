import pandas as pd

df = pd.read_csv("ml/test_runs.csv").sort_values(["test", "run"])
df["fail"] = (df["result"] == "fail").astype(int)


def flip_rate(results):
    flips = (results.diff().dropna() != 0).sum()
    return flips / (len(results) - 1)


rates = df.groupby("test")["fail"].apply(flip_rate).sort_values(ascending=False)
print("Flip rate per test:")
for test, rate in rates.items():
    print(f"  {test}: {rate:.2f}")

with open("quarantine.txt", "w") as f:
    for test, rate in rates.items():
        if rate >= 0.20:
            f.write(test + "\n")