import os
import subprocess
import sys
import tempfile
import time

import joblib
import pandas as pd

FEATURES = ["files_changed", "lines_changed", "deps_updated",
            "test_duration_trend", "author_recent_commits"]


def git(*args):
    return subprocess.run(["git", *args], capture_output=True, text=True,
                          check=True).stdout.strip()


def suite_seconds(folder):
    """Median time of three test runs in the given folder."""
    times = []
    for _ in range(3):
        start = time.perf_counter()
        subprocess.run([sys.executable, "-m", "pytest", "tests", "-q"],
                       cwd=folder, capture_output=True)
        times.append(time.perf_counter() - start)
    return sorted(times)[1]


def duration_trend(base):
    """Relative change in test run time compared with the base branch."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = os.path.join(tmp, "base")
        git("worktree", "add", "--detach", folder, base)
        try:
            old = suite_seconds(folder)
        finally:
            git("worktree", "remove", "--force", folder)
    return round(suite_seconds(".") / old - 1, 3)


def recent_commits(base):
    """Commits on the base branch by this change's author, last 30 days."""
    author = git("log", "-1", "--no-merges", "--format=%ae")
    return int(git("rev-list", "--count", "--since=30.days",
                   f"--author={author}", base))


def diff_features(base):
    out = git("diff", "--numstat", f"{base}...HEAD")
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
            "deps_updated": deps,
            "test_duration_trend": duration_trend(base),
            "author_recent_commits": recent_commits(base)}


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

# reason score: model weight (or importance) * feature value, largest first
weights = (model.coef_[0] if hasattr(model, "coef_")
           else model.feature_importances_)
scores = pd.Series(weights * row.iloc[0].values, index=FEATURES)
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