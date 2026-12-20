"""
Customer Churn & Retention Analytics — reproducible analysis.

Dataset: IBM Telco Customer Churn (7,043 customers), the sample dataset
published by IBM (also on Kaggle as "Telco Customer Churn" by blastchar).
Source CSV: https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv

Pipeline: download -> clean -> retention/churn segmentation -> CLV ->
churn prediction (logistic regression vs gradient boosting) -> export
compact data.json for the dashboard.

Run:  pip install pandas scikit-learn && python analysis.py
"""
import io
import json
import urllib.request

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix,
                             precision_score, recall_score, roc_auc_score)
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

URL = ("https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/"
       "master/data/Telco-Customer-Churn.csv")


def load_and_clean() -> pd.DataFrame:
    raw = urllib.request.urlopen(URL).read().decode("utf-8")
    df = pd.read_csv(io.StringIO(raw))
    print(f"raw: {df.shape[0]} rows x {df.shape[1]} cols")

    # TotalCharges has blank strings for tenure=0 customers -> NaN -> 0
    # (they have not been billed yet, so 0 is the honest value).
    df["TotalCharges"] = pd.to_numeric(df["TotalCharges"], errors="coerce")
    blanks = int(df["TotalCharges"].isna().sum())
    df["TotalCharges"] = df["TotalCharges"].fillna(0)

    df = df.drop_duplicates(subset="customerID")
    df["churn"] = (df["Churn"] == "Yes").astype(int)
    df["tenure_band"] = pd.cut(
        df["tenure"], [-1, 6, 12, 24, 48, 100],
        labels=["0-6 mo", "7-12 mo", "13-24 mo", "25-48 mo", "49+ mo"])
    df["charge_band"] = pd.cut(
        df["MonthlyCharges"], [0, 35, 55, 75, 95, 200],
        labels=["<= $35", "$36-55", "$56-75", "$76-95", "$96+"])
    print(f"clean: {len(df)} customers, {blanks} blank TotalCharges set to 0, "
          f"churn rate {df.churn.mean():.2%}")
    return df


def segment_churn(df: pd.DataFrame, col: str) -> dict:
    g = df.groupby(col, observed=True)["churn"].agg(["mean", "count"])
    return {str(k): {"churn_rate": round(float(v["mean"]), 4),
                     "customers": int(v["count"])}
            for k, v in g.iterrows()}


def add_clv(df: pd.DataFrame) -> pd.DataFrame:
    """Transparent CLV model.

    Monthly churn hazard for a segment is approximated from the observed
    churn share over the average observed tenure, then:
        expected remaining months = min(60, 1 / monthly_hazard)
        predicted CLV = MonthlyCharges x expected remaining months
    Segment = Contract x tenure band (the two strongest retention drivers).
    The 60-month cap avoids absurd lifetimes for near-zero hazard segments.
    Historical value (TotalCharges) is reported separately.
    """
    seg = df.groupby(["Contract", "tenure_band"], observed=True).agg(
        churn_share=("churn", "mean"), avg_tenure=("tenure", "mean"))
    # Convert cumulative churn share over avg tenure to a monthly hazard:
    # survival = (1-h)^t  =>  h = 1 - survival^(1/t)
    survival = (1 - seg["churn_share"]).clip(lower=0.01)
    hazard = 1 - survival ** (1 / seg["avg_tenure"].clip(lower=1))
    seg["expected_months"] = (1 / hazard.clip(lower=1 / 60)).clip(upper=60)

    df = df.join(seg[["expected_months"]],
                 on=["Contract", "tenure_band"])
    df["clv"] = (df["MonthlyCharges"] * df["expected_months"]).round(2)
    return df


def train_models(df: pd.DataFrame):
    features = ["gender", "SeniorCitizen", "Partner", "Dependents", "tenure",
                "PhoneService", "MultipleLines", "InternetService",
                "OnlineSecurity", "OnlineBackup", "DeviceProtection",
                "TechSupport", "StreamingTV", "StreamingMovies", "Contract",
                "PaperlessBilling", "PaymentMethod", "MonthlyCharges",
                "TotalCharges"]
    X, y = df[features], df["churn"]
    X_tr, X_te, y_tr, y_te = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y)
    numeric = ["tenure", "MonthlyCharges", "TotalCharges", "SeniorCitizen"]
    categorical = [c for c in features if c not in numeric]
    pre = ColumnTransformer([
        ("num", StandardScaler(), numeric),
        ("cat", OneHotEncoder(handle_unknown="ignore"), categorical)])

    models = {
        "logistic_regression": LogisticRegression(max_iter=1000),
        "gradient_boosting": HistGradientBoostingClassifier(random_state=42),
    }
    results = {}
    fitted = {}
    for name, model in models.items():
        pipe = Pipeline([("pre", pre), ("model", model)])
        pipe.fit(X_tr, y_tr)
        prob = pipe.predict_proba(X_te)[:, 1]
        pred = (prob >= 0.5).astype(int)
        results[name] = {
            "accuracy": round(float(accuracy_score(y_te, pred)), 4),
            "precision": round(float(precision_score(y_te, pred)), 4),
            "recall": round(float(recall_score(y_te, pred)), 4),
            "roc_auc": round(float(roc_auc_score(y_te, prob)), 4),
            "confusion_matrix": confusion_matrix(y_te, pred).tolist(),
        }
        fitted[name] = pipe
        print(name, results[name])

    # Score every customer with the better-AUC model for the dashboard.
    best = max(results, key=lambda k: results[k]["roc_auc"])
    df["risk"] = fitted[best].predict_proba(X)[:, 1].round(4)
    df["risk_band"] = pd.cut(df["risk"], [-0.01, 0.25, 0.5, 0.75, 1.01],
                             labels=["Low (<25%)", "Medium (25-50%)",
                                     "High (50-75%)", "Critical (75%+)"])

    # Drivers from logistic regression coefficients (interpretable).
    lr = fitted["logistic_regression"]
    names = lr.named_steps["pre"].get_feature_names_out()
    coefs = lr.named_steps["model"].coef_[0]
    drivers = sorted(zip(names, coefs), key=lambda t: -abs(t[1]))[:12]
    driver_list = [{"feature": n.split("__", 1)[-1],
                    "coefficient": round(float(c), 3)} for n, c in drivers]
    return results, best, driver_list


def main():
    df = load_and_clean()
    df = add_clv(df)
    results, best, drivers = train_models(df)

    retention = 1 - df["churn"].mean()
    churners = df[df.churn == 1]
    high_risk = df[df.risk >= 0.5]
    summary = {
        "customers": int(len(df)),
        "churned": int(df.churn.sum()),
        "churn_rate": round(float(df.churn.mean()), 4),
        "retention_rate": round(float(retention), 4),
        "avg_monthly_charges": round(float(df.MonthlyCharges.mean()), 2),
        "avg_tenure_months": round(float(df.tenure.mean()), 1),
        "avg_clv": round(float(df.clv.mean()), 2),
        "median_clv": round(float(df.clv.median()), 2),
        "monthly_revenue": round(float(df.MonthlyCharges.sum()), 2),
        "revenue_lost_monthly": round(float(churners.MonthlyCharges.sum()), 2),
        "revenue_at_risk_monthly": round(
            float(high_risk.MonthlyCharges.sum()), 2),
        "high_risk_customers": int(len(high_risk)),
        "best_model": best,
        "models": results,
        "drivers": drivers,
        "segments": {c: segment_churn(df, c) for c in [
            "Contract", "PaymentMethod", "InternetService", "tenure_band",
            "charge_band", "TechSupport", "OnlineSecurity"]},
        "clv_by_contract": {
            str(k): round(float(v), 2)
            for k, v in df.groupby("Contract")["clv"].mean().items()},
    }
    print(json.dumps(summary, indent=2))

    cols = ["customerID", "Contract", "InternetService", "PaymentMethod",
            "tenure_band", "SeniorCitizen", "risk_band", "churn",
            "MonthlyCharges", "clv", "risk", "tenure", "TechSupport",
            "OnlineSecurity", "Partner", "Dependents", "charge_band",
            "TotalCharges"]
    out = df[cols].copy()
    for c in ["tenure_band", "risk_band", "charge_band"]:
        out[c] = out[c].astype(str)
    payload = {"summary": summary, "columns": cols,
               "rows": out.values.tolist()}
    with open("data.json", "w") as f:
        json.dump(payload, f, separators=(",", ":"))
    print("wrote data.json")


if __name__ == "__main__":
    main()
