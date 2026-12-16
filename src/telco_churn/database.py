import os
from importlib.resources import files

import pandas as pd

from .data import SERVICE_COLUMNS


def load_to_postgres(customers: pd.DataFrame, predictions: pd.DataFrame) -> None:
    """Refresh both project tables together, rolling back either failure."""
    url = os.getenv("TELCO_DATABASE_URL")
    if not url:
        raise ValueError("Set TELCO_DATABASE_URL before using --load-postgres")

    try:
        from sqlalchemy import create_engine

        engine = create_engine(url)
    except ImportError as exc:
        raise ImportError('Install PostgreSQL support with pip install -e ".[postgres]"') from exc

    schema = files("telco_churn").joinpath("schema.sql").read_text(encoding="utf-8")
    # Service fields are already stored in telco.customers.
    scores = predictions.drop(columns=SERVICE_COLUMNS)
    try:
        with engine.begin() as connection:
            connection.exec_driver_sql(schema)
            connection.exec_driver_sql("TRUNCATE telco.customer_predictions, telco.customers")
            for table, rows in [("customers", customers), ("customer_predictions", scores)]:
                rows.to_sql(
                    table, connection, schema="telco", if_exists="append", index=False, chunksize=1000
                )
    finally:
        engine.dispose()
