from pathlib import Path

import numpy as np
import pandas as pd

EXPECTED_COLUMNS = [
    "customerID",
    "gender",
    "SeniorCitizen",
    "Partner",
    "Dependents",
    "tenure",
    "PhoneService",
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaperlessBilling",
    "PaymentMethod",
    "MonthlyCharges",
    "TotalCharges",
    "Churn",
]
NUMERIC_COLUMNS = ["SeniorCitizen", "tenure", "MonthlyCharges", "TotalCharges"]
SERVICE_COLUMNS = ["InternetService", "OnlineSecurity", "TechSupport"]
SEGMENTS = ["Contract", "PaymentMethod", *SERVICE_COLUMNS]


def load_and_clean(path: str | Path) -> pd.DataFrame:
    """Validate the source rows and preserve the original customer order."""
    if not Path(path).is_file():
        raise FileNotFoundError(f"Dataset not found at {path}. See data/README.md for setup.")
    frame = pd.read_csv(
        path,
        dtype={"customerID": "string", "TotalCharges": "string"},
        keep_default_na=False,
        na_values=[""],
    )
    missing = sorted(set(EXPECTED_COLUMNS) - set(frame))
    if missing:
        raise ValueError(f"Missing columns: {', '.join(missing)}")

    frame = frame[EXPECTED_COLUMNS].copy()
    ids = frame["customerID"].str.strip()
    if ids.fillna("").eq("").any() or ids.duplicated().any():
        raise ValueError("customerID must be present and unique")
    frame["customerID"] = ids
    frame["Churn"] = frame["Churn"].astype("string").str.strip()
    if not frame["Churn"].isin(["Yes", "No"]).all():
        raise ValueError("Churn must contain only Yes or No")

    # New customers have a blank total before their first bill.
    totals = frame["TotalCharges"].fillna("").str.strip()
    frame["TotalCharges"] = totals.mask(totals.eq("") & frame["tenure"].eq(0), "0")
    for column in NUMERIC_COLUMNS:
        values = pd.to_numeric(frame[column], errors="coerce").astype(float)
        if not np.isfinite(values).all() or (values < 0).any():
            raise ValueError(f"{column} must contain finite, non-negative numbers")
        frame[column] = values
    if not frame["SeniorCitizen"].isin([0, 1]).all():
        raise ValueError("SeniorCitizen must be 0 or 1")
    if (frame["tenure"] % 1 != 0).any():
        raise ValueError("tenure must contain whole months")
    return frame.astype({"SeniorCitizen": int, "tenure": int})
