import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (confusion_matrix, f1_score, precision_score,
                             recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split

OLD_FEATURES = ["files_changed", "lines_changed", "deps_updated"]
FEATURES = OLD_FEATURES + ["test_duration_trend", "author_recent_commits"]
df = pd.read_csv("ml/build_history.csv")

train, test = train_test_split(df, test_size=0.25, stratify=df["failed"],
                               random_state=42)


def evaluate(model, features):
    model.fit(train[features], train["failed"])
    pred = model.predict(test[features])
    proba = model.predict_proba(test[features])[:, 1]
    tn, fp, fn, tp = confusion_matrix(test["failed"], pred).ravel()
    return {"precision": precision_score(test["failed"], pred),
            "recall": recall_score(test["failed"], pred),
            "false_alarm": fp / (fp + tn),
            "f1": f1_score(test["failed"], pred),
            "roc_auc": roc_auc_score(test["failed"], proba)}


table = ["| Model | Features | Precision | Recall | False alarm rate |",
         "|---|---|---|---|---|"]
new_models, new_scores = {}, {}
for label, features in [("before (3)", OLD_FEATURES), ("after (5)", FEATURES)]:
    for name, model in [("logreg", LogisticRegression(max_iter=5000)),
                        ("forest", RandomForestClassifier(random_state=42))]:
        m = evaluate(model, features)
        print(f"{label} {name}: precision={m['precision']:.3f} "
              f"recall={m['recall']:.3f} "
              f"false_alarm_rate={m['false_alarm']:.3f} "
              f"roc_auc={m['roc_auc']:.3f}")
        table.append(f"| {name} | {label} | {m['precision']:.3f} | "
                     f"{m['recall']:.3f} | {m['false_alarm']:.3f} |")
        if features == FEATURES:
            new_models[name], new_scores[name] = model, m["f1"]

best = max(new_scores, key=new_scores.get)
choice = (f"I chose {best} with five features because it has the higher "
          f"F1 score ({new_scores[best]:.3f}), which balances precision "
          "and recall.")
print(choice)

importances = pd.Series(new_models["forest"].feature_importances_,
                        index=FEATURES)
print("\nTop 3 random forest feature importances:")
for feature, value in importances.nlargest(3).items():
    print(f"  {feature}: {value:.3f}")

with open("ml/metrics.md", "w") as f:
    f.write("# Model comparison\n\nSame data and same train/test split "
            "for every row.\n\n" + "\n".join(table) + f"\n\n{choice}\n")

joblib.dump(new_models[best], "ml/model.joblib")