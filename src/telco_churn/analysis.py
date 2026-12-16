import pandas as pd

from .data import SEGMENTS


def segment_churn(customers: pd.DataFrame) -> pd.DataFrame:
    """Count each customer once per dimension. Rates are fractions from 0 to 1."""
    churned = customers["Churn"].eq("Yes")
    groups = []
    for dimension in SEGMENTS:
        segment = customers[dimension].rename("segment")
        counts = churned.groupby(segment, dropna=False).agg(
            customers="size", churned="sum", churn_rate="mean"
        )
        counts = counts.reset_index()
        counts.insert(0, "dimension", dimension)
        groups.append(counts)
    return pd.concat(groups, ignore_index=True)
