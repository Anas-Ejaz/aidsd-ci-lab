import os
import subprocess
import sys

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated"]


def diff_features(base):
    out = subprocess.run(["git", "diff", "--numstat", f"{base}...HEAD"],
                         capture_output=True, text=True, check=True).stdout
    files = lines = deps = 0
    for row in out.splitlines():
        added, deleted, path = row.split("\t")
        added = 0 if added == "-" else int(added)        # binary files show -
        deleted = 0 if deleted == "-" else int(deleted)
        files += 1
        lines += added + deleted
        if path == "requirements.txt":
            deps += added
    return {"files_changed": files, "lines_changed": lines,
            "deps_updated": deps}


feats = diff_features(sys.argv[1] if len(sys.argv) > 1 else "origin/main")

model = joblib.load("ml/model.joblib")
row = pd.DataFrame([feats])[FEATURES]
probability = model.predict_proba(row)[0, 1]

if probability < 0.30:
    level = "LOW"
elif probability < 0.60:
    level = "MEDIUM"
else:
    level = "HIGH"

# reason score: model weight * feature value, largest first
scores = pd.Series(model.coef_[0] * row.iloc[0].values, index=FEATURES)
reasons = [f"{name} = {feats[name]}" for name in scores.nlargest(2).index]

headline = f"Build risk: {level} ({probability:.2f})"
print(headline)
print("Top reasons: " + ", ".join(reasons))

with open("risk_comment.md", "w") as f:
    f.write(f"## {headline}\n\nTop reasons:\n")
    f.writelines(f"- {reason}\n" for reason in reasons)
    if level == "HIGH":
        f.write("\n**Extra review required.**\n")

with open("risk_level.txt", "w") as f:
    f.write(level)

if os.environ.get("GITHUB_OUTPUT"):
    with open(os.environ["GITHUB_OUTPUT"], "a") as f:
        f.write(f"level={level}\n")