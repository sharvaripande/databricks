import logging
import numpy as np
import pandas as pd

logger = logging.getLogger(__name__)

def validate_demand_data(df):

    if not isinstance(df,pd.DataFrame):
        raise TypeError("Input must be a pandas dataframe")

    required_Columns = [
        "Date",
        "ProductID",
        "Region",
        "ForecastQty"
    ]

    missing = set(required_Columns) - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing required columns: {sorted(missing)}"
        )

    if df.empty:
        logger.warning("Received an empty dataframe")

        return df.copy(), df.copy()

    #Work on a copy to avoid modifying the original dataframe
    result = df.copy()

    #Normalize string columns
    for col in ["Products","Region"]:
        result[col] = result[col].str.strip()

    #Convert date values
    parsed_dates = pd.to_datetime(
        result["Date"],
        errors="coerce"
    )

    #Convert forecast quantity
    numeric_qty = pd.to_numeric(
        result["ForecastQty"],
        errors="coerce"
    )

    #Initialize rejection reasons
    reasons = pd.Series(
        "",
        index = result.index,
        dtype="object"
    )

    

    