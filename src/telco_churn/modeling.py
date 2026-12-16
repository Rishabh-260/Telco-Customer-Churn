import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_predict, train_test_split
from sklearn.pipeline import Pipeline, make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .data import NUMERIC_COLUMNS, SEGMENTS

RANDOM_STATE = 42
TEST_SIZE = 0.20
THRESHOLD = 0.50
FOLDS = 5


def _inputs(customers: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    features = customers.drop(columns=["customerID", "Churn"])
    target = customers["Churn"].eq("Yes").astype("int8")
    return features, target


def _pipeline(classifier: LogisticRegression | RandomForestClassifier) -> Pipeline:
    numeric = StandardScaler() if isinstance(classifier, LogisticRegression) else "passthrough"
    categorical = make_pipeline(
        SimpleImputer(strategy="most_frequent"), OneHotEncoder(handle_unknown="ignore")
    )
    preprocess = ColumnTransformer([("numeric", numeric, NUMERIC_COLUMNS)], remainder=categorical)
    return make_pipeline(preprocess, classifier)


def evaluate_models(customers: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, Pipeline]]:
    """Fit both pipelines on the same training rows and evaluate on the same holdout."""
    features, target = _inputs(customers)
    X_train, X_test, y_train, y_test = train_test_split(
        features, target, stratify=target, test_size=TEST_SIZE, random_state=RANDOM_STATE
    )
    models = {
        "logistic_regression": _pipeline(
            LogisticRegression(max_iter=2000, solver="liblinear", random_state=RANDOM_STATE)
        ),
        "random_forest": _pipeline(
            RandomForestClassifier(
                n_estimators=400,
                min_samples_leaf=2,
                class_weight="balanced_subsample",
                random_state=RANDOM_STATE,
                n_jobs=-1,
            )
        ),
    }
    rows = []
    for name, model in models.items():
        model.fit(X_train, y_train)
        probabilities = model.predict_proba(X_test)[:, 1]
        predicted = probabilities >= THRESHOLD
        tn, fp, fn, tp = confusion_matrix(y_test, predicted, labels=[0, 1]).ravel()
        rows.append(
            {
                "model": name,
                "roc_auc": roc_auc_score(y_test, probabilities),
                "recall": recall_score(y_test, predicted, zero_division=0),
                "precision": precision_score(y_test, predicted, zero_division=0),
                "f1": f1_score(y_test, predicted, zero_division=0),
                "accuracy": accuracy_score(y_test, predicted),
                "threshold": THRESHOLD,
                "true_negative": tn,
                "false_positive": fp,
                "false_negative": fn,
                "true_positive": tp,
                "test_rows": len(y_test),
            }
        )
    return pd.DataFrame(rows), models


def score_customers(customers: pd.DataFrame, logistic_model: Pipeline) -> pd.DataFrame:
    """Cross-validation fits fresh pipeline clones, excluding each scored row from training."""
    features, target = _inputs(customers)
    folds = StratifiedKFold(n_splits=FOLDS, shuffle=True, random_state=RANDOM_STATE)
    probabilities = cross_val_predict(logistic_model, features, target, cv=folds, method="predict_proba")[
        :, 1
    ]

    scores = customers[["customerID", "Churn", *SEGMENTS, "tenure", "MonthlyCharges"]].copy()
    scores["churn_probability"] = probabilities
    scores["predicted_churn"] = (probabilities >= THRESHOLD).astype("int8")
    scores["estimated_monthly_charges_at_risk"] = scores["MonthlyCharges"] * scores["predicted_churn"]
    scores["model_name"] = f"logistic_regression_{FOLDS}fold_oof"
    return scores
