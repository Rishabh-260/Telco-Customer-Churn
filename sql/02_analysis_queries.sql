-- Overall observed churn
SELECT COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE "Churn" = 'Yes') AS churned,
       ROUND(100 * AVG(("Churn" = 'Yes')::int), 2) AS churn_rate_pct
FROM telco.customers;

-- Match the five dimensions in segment_churn.csv
SELECT dimension, segment, COUNT(*) AS customers,
       COUNT(*) FILTER (WHERE "Churn" = 'Yes') AS churned,
       ROUND(100 * AVG(("Churn" = 'Yes')::int), 2) AS churn_rate_pct
FROM telco.customers
CROSS JOIN LATERAL (VALUES
    ('Contract', "Contract"),
    ('PaymentMethod', "PaymentMethod"),
    ('InternetService', "InternetService"),
    ('OnlineSecurity', "OnlineSecurity"),
    ('TechSupport', "TechSupport")
) AS segments(dimension, segment)
GROUP BY dimension, segment
ORDER BY dimension, churn_rate_pct DESC;

-- Flagged customers and monthly charges by contract, including the overall total
SELECT COALESCE("Contract", 'All contracts') AS contract,
       COUNT(*) AS flagged_customers,
       COALESCE(SUM(estimated_monthly_charges_at_risk), 0) AS estimated_monthly_charges_at_risk
FROM telco.customer_predictions
WHERE predicted_churn = 1
GROUP BY ROLLUP ("Contract")
ORDER BY estimated_monthly_charges_at_risk DESC;
