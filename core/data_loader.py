"""
Data loading and initial processing.
"""

import pandas as pd
from config.constants import UCA_TO_PRODUCT_TYPE
from config.constants import COLUMN_NAMES, DATE_FORMAT, DATA_FILE_PATH
from core.classifiers import (
    classify_deposit_type,
    classify_product,
    classify_savings_account_type
)


def load_raw_data(filepath=DATA_FILE_PATH):
    """
    Loads CSV file into DataFrame.
    """
    return pd.read_csv(filepath)


def clean_date_column(dataframe):
    """
    Converts date strings to datetime objects.
    """
    dataframe[COLUMN_NAMES['fecha']] = pd.to_datetime(
        dataframe[COLUMN_NAMES['fecha']], 
        format=DATE_FORMAT,
        errors='coerce'
    )
    return dataframe


def clean_amount_column(dataframe):
    """
    Removes commas and converts amounts to float.
    """
    dataframe[COLUMN_NAMES['monto']] = (
        dataframe[COLUMN_NAMES['monto']]
        .astype(str)
        .str.replace(',', '')
        .astype(float)
    )
    return dataframe


def add_classification_columns(dataframe):
    """
    Adds all classification columns to the dataframe.
    """
    dataframe['tipo_deposito'] = dataframe[COLUMN_NAMES['uca']].apply(
        classify_deposit_type
    )
    
    dataframe['producto'] = dataframe[COLUMN_NAMES['uca']].apply(
        classify_product
    )
    
    dataframe['tipo_cuenta_ahorro'] = pd.NA
    sight_mask = dataframe[COLUMN_NAMES['uca']] == 7
    dataframe.loc[sight_mask, 'tipo_cuenta_ahorro'] = dataframe.loc[
        sight_mask, COLUMN_NAMES['descripcion']
    ].apply(classify_savings_account_type)
    
    return dataframe


def load_and_process_data(filepath=DATA_FILE_PATH):
    """
    Main function to load and fully process the dataset.
    """
    dataframe = load_raw_data(filepath)
    dataframe = clean_date_column(dataframe)
    dataframe = clean_amount_column(dataframe)
    dataframe = add_classification_columns(dataframe)
    
    return dataframe

def add_classification_columns(dataframe):
    """
    Adds all classification columns to the dataframe.
    """
    dataframe['tipo_deposito'] = dataframe[COLUMN_NAMES['uca']].apply(
        classify_deposit_type
    )
    
    dataframe['producto'] = dataframe[COLUMN_NAMES['uca']].apply(
        classify_product
    )
    
    # Add product type for general filtering
    dataframe['tipo_producto_filtro'] = dataframe[COLUMN_NAMES['uca']].map(
        UCA_TO_PRODUCT_TYPE
    )
    
    dataframe['tipo_cuenta_ahorro'] = pd.NA
    sight_mask = dataframe[COLUMN_NAMES['uca']] == 7
    dataframe.loc[sight_mask, 'tipo_cuenta_ahorro'] = dataframe.loc[
        sight_mask, COLUMN_NAMES['descripcion']
    ].apply(classify_savings_account_type)
    
    return dataframe