"""Smart Crop Advisor - model training & evaluation.

Dataset: Crop_recommendation.csv from Avishkar0308/crop-recommender
(2,200 rows, 22 crops, 7 features: N, P, K, temperature, humidity, pH, rainfall).

Compares Random Forest, Extra Trees and Gaussian Naive Bayes with
stratified 5-fold cross-validation + an 80/20 stratified hold-out.
A compact Random Forest (60 trees, depth<=10) is exported to model.json
and runs exactly in the browser (no server). GaussianNB matched on CV but
behaved poorly on out-of-distribution farm inputs, so it was not shipped.

Run:  python analysis.py [path-to-Crop_recommendation.csv]
Requires: pandas, numpy, scikit-learn.
"""
import json, sys
import numpy as np
import pandas as pd
from sklearn.ensemble import ExtraTreesClassifier, RandomForestClassifier
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.naive_bayes import GaussianNB

FEATURES = ["N", "P", "K", "temperature", "humidity", "ph", "rainfall"]

def main(csv_path):
    df = pd.read_csv(csv_path)
    df = df.dropna()
    X, y = df[FEATURES].to_numpy(float), df["label"].to_numpy()
    models = {
        "Random Forest": RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1),
        "Extra Trees": ExtraTreesClassifier(n_estimators=300, random_state=42, n_jobs=-1),
        "Gaussian Naive Bayes": GaussianNB(),
    }
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, stratify=y, random_state=42)
    results = {}
    for name, model in models.items():
        cv_pred = cross_val_predict(model, X, y, cv=cv)
        model.fit(Xtr, ytr)
        hold_pred = model.predict(Xte)
        results[name] = {
            "cv_accuracy": round(float(accuracy_score(y, cv_pred)), 4),
            "cv_macro_f1": round(float(f1_score(y, cv_pred, average="macro")), 4),
            "holdout_accuracy": round(float(accuracy_score(yte, hold_pred)), 4),
            "holdout_macro_f1": round(float(f1_score(yte, hold_pred, average="macro")), 4),
        }
        print(name, results[name])

    rf = RandomForestClassifier(n_estimators=300, random_state=42, n_jobs=-1).fit(X, y)
    importance = {f: round(float(v), 4) for f, v in zip(FEATURES, rf.feature_importances_)}

    compact = RandomForestClassifier(n_estimators=60, max_depth=10,
                                     min_samples_leaf=2, random_state=42, n_jobs=-1)
    cv_pred = cross_val_predict(compact, X, y, cv=cv)
    compact.fit(Xtr, ytr)
    results["Compact Random Forest (shipped)"] = {
        "cv_accuracy": round(float(accuracy_score(y, cv_pred)), 4),
        "cv_macro_f1": round(float(f1_score(y, cv_pred, average="macro")), 4),
        "holdout_accuracy": round(float(accuracy_score(yte, compact.predict(Xte))), 4),
        "holdout_macro_f1": round(float(f1_score(yte, compact.predict(Xte), average="macro")), 4),
    }
    print("Compact Random Forest (shipped)", results["Compact Random Forest (shipped)"])
    compact.fit(X, y)
    trees = []
    for est in compact.estimators_:
        t = est.tree_
        trees.append({
            "f": [int(v) for v in t.feature],
            "th": [round(float(v), 4) for v in t.threshold],
            "l": [int(v) for v in t.children_left],
            "r": [int(v) for v in t.children_right],
            "v": [[int(i) for i in np.nonzero(row[0])[0]] +
                  [round(float(row[0][i] / row[0].sum()), 4) for i in np.nonzero(row[0])[0]]
                  for row in t.value],
        })
    profiles = {}
    for label in sorted(df["label"].unique()):
        sub = df[df["label"] == label][FEATURES]
        profiles[label] = {f: [round(float(sub[f].mean()), 2), round(float(sub[f].std()), 2)] for f in FEATURES}

    export = {
        "features": FEATURES,
        "classes": [str(c) for c in compact.classes_],
        "trees": trees,
        "profiles": profiles,
        "feature_importance": importance,
        "metrics": results,
        "dataset": {"rows": int(len(df)), "crops": int(df["label"].nunique()),
                    "source": "Crop_recommendation.csv (Avishkar0308/crop-recommender)"},
    }
    with open("model.json", "w") as fh:
        json.dump(export, fh)
    print("Wrote model.json", len(df), "rows,", df["label"].nunique(), "crops")
    print("Feature importance:", importance)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Crop_recommendation.csv")
