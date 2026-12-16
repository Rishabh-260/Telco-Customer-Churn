# Input data

Save the [IBM CSV](https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv) at `data/raw/Telco-Customer-Churn.csv` or supply a different path with `--input`. Git ignores files under `data/raw/`.

The [loader](../src/telco_churn/data.py) expects the 21 original columns. It trims customer IDs and churn labels, rejects duplicate or empty IDs and requires `Yes` or `No` for churn. Numeric values must be finite and non-negative. Tenure uses whole months and `SeniorCitizen` uses 0 or 1.

A blank `TotalCharges` for a customer with zero tenure becomes zero. This preserves all 7,043 sample rows. Invalid charge values raise an error.
