# Power BI starter

The project contains one blank report page and a semantic model with 13 columns and six measures.

1. Run `telco-churn` from the repository root.
2. In the [customer predictions table](TelcoChurn.SemanticModel/definition/tables/customer_predictions.tmdl), replace `PATH_TO_CUSTOMER_PREDICTIONS.csv` with the absolute path to `reports/generated/customer_predictions.csv`.
3. Open [TelcoChurn.pbip](TelcoChurn.pbip) in Power BI Desktop and select **Refresh**.

Use contract, payment method, internet service, online security and technical support to filter observed churn and estimated monthly charges at risk. The model reads the risk flag and charge exposure directly from the CSV. Refresh after each pipeline run.

The [project shortcut](https://developer.microsoft.com/json-schemas/fabric/pbip/pbipProperties/1.0.0/schema.json) points to the [report definition](https://learn.microsoft.com/en-us/power-bi/developer/projects/projects-report). All DAX measures live in the table definition.
