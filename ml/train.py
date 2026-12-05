import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (confusion_matrix, precision_score, recall_score,
                             roc_auc_score)
from sklearn.model_selection import train_test_split

FEATURES = ["files_changed", "lines_changed", "deps_updated"]
df = pd.read_csv("ml/build_history.csv")

X_train, X_test, y_train, y_test = train_test_split(
    df[FEATURES], df["failed"], test_size=0.25,
    stratify=df["failed"], random_state=42)

models = {"logreg": LogisticRegression(max_iter=5000),
          "forest": RandomForestClassifier(random_state=42)}

for name, model in models.items():
    model.fit(X_train, y_train)
    pred = model.predict(X_test)
    proba = model.predict_proba(X_test)[:, 1]   # ROC-AUC needs probabilities
    tn, fp, fn, tp = confusion_matrix(y_test, pred).ravel()
    print(f"{name}: precision={precision_score(y_test, pred):.3f} "
          f"recall={recall_score(y_test, pred):.3f} "
          f"false_alarm_rate={fp / (fp + tn):.3f} "
          f"roc_auc={roc_auc_score(y_test, proba):.3f}")

importances = pd.Series(models["forest"].feature_importances_, index=FEATURES)
print("\nTop 3 random forest feature importances:")
for feature, value in importances.nlargest(3).items():
    print(f"  {feature}: {value:.3f}")

joblib.dump(models["logreg"], "ml/model.joblib")