# Telecom customer churn and retention

`telco-churn` measures churn across five customer segments, compares two classifiers and scores each customer for retention analysis. Python runs the full analysis locally.

## Original project results

Across **7,043 customers**, the overall churn rate was **26.54%**. Churn varied by contract length, from **42.71%** for month-to-month customers to **2.83%** for customers on two-year contracts.

The original project summary reported the following results for logistic regression on the held-out test set.

| Model | Test customers | ROC AUC | Churn recall |
| --- | ---: | ---: | ---: |
| Logistic regression | 1,409 | **0.841** | **78.34%** |

## Run the project

Use Python 3.10 or later. Save [IBM's Telco Customer Churn CSV](https://raw.githubusercontent.com/IBM/telco-customer-churn-on-icp4d/master/data/Telco-Customer-Churn.csv) as `data/raw/Telco-Customer-Churn.csv`. See the [input requirements](data/README.md) for details.

Run these commands in PowerShell from the repository root.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e .
telco-churn
```

The command prints observed churn, holdout results and flagged monthly charges. Use `--input` and `--output-dir` to change the default paths.

| File in `reports/generated/` | Contents |
| --- | --- |
| `segment_churn.csv` | Counts and churn rates by contract, payment method, internet service, online security and technical support |
| `model_metrics.csv` | Holdout metrics, threshold and confusion matrix counts for both models |
| `customer_predictions.csv` | One row per customer with segment fields, probability, risk flag and monthly charges at risk |

## How the current pipeline works

**Model evaluation.** Logistic regression and random forest use the same stratified 80/20 split with seed 42. Of the 21 input columns, 19 serve as predictors. The pipeline excludes `customerID` and the target, `Churn`. Both models learn categorical imputation and one-hot encoding from the training rows. Logistic regression also standardizes numeric inputs. Each run records its measured results in `model_metrics.csv`.

**Customer scores.** Five stratified folds with seed 42 give each customer a logistic regression probability from a model trained on other customers. The pipeline flags probabilities of 0.5 or higher and sums those customers' monthly charges to estimate exposure for retention planning.

