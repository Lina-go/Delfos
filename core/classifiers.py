"""
Classification functions for financial products.
Each function has a single, clear responsibility.
"""

import pandas as pd
import numpy as np
from config.constants import UCA_CLASSIFICATION, SIGHT_DEPOSIT_MAPPING


def classify_deposit_type(uca_code):
    """
    Maps UCA code to deposit category.
    """
    if uca_code in UCA_CLASSIFICATION:
        return UCA_CLASSIFICATION[uca_code]['categoria']
    return np.nan


def classify_product(uca_code):
    """
    Maps UCA code to specific product name.
    """
    if uca_code in UCA_CLASSIFICATION:
        return UCA_CLASSIFICATION[uca_code]['producto']
    return np.nan


def classify_savings_account_type(description):
    """
    Maps savings account description to standardized category.
    """
    if pd.isna(description):
        return np.nan
    
    description_clean = str(description).strip()
    
    if description_clean in SIGHT_DEPOSIT_MAPPING:
        return SIGHT_DEPOSIT_MAPPING[description_clean]
    
    return 'OTROS'