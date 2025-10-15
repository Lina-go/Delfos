"""
Data aggregation functions.
Each function performs a specific aggregation.
"""

import pandas as pd
from config.constants import COLUMN_NAMES


def calculate_basic_metrics(dataframe):
    """
    Calculates summary statistics for a dataset.
    """
    return {
        'tasa_promedio': dataframe[COLUMN_NAMES['tasa']].mean(),
        'tasa_min': dataframe[COLUMN_NAMES['tasa']].min(),
        'tasa_max': dataframe[COLUMN_NAMES['tasa']].max(),
        'monto_total': dataframe[COLUMN_NAMES['monto']].sum(),
        'num_entidades': dataframe[COLUMN_NAMES['nombre_entidad']].nunique(),
        'num_registros': len(dataframe)
    }


def get_top_entities_by_amount(dataframe, top_n=10):
    """
    Returns top N entities by total captured amount.
    """
    return (
        dataframe
        .groupby(COLUMN_NAMES['nombre_entidad'])[COLUMN_NAMES['monto']]
        .sum()
        .sort_values(ascending=False)
        .head(top_n)
        .reset_index()
    )


def get_average_rate_by_entity(dataframe):
    """
    Returns average rate for each entity.
    """
    return (
        dataframe
        .groupby(COLUMN_NAMES['nombre_entidad'])[COLUMN_NAMES['tasa']]
        .mean()
        .reset_index()
        .sort_values(by=COLUMN_NAMES['tasa'], ascending=True)
    )

def apply_filters(dataframe, filter_config):
    """
    Applies multiple filters to dataframe based on configuration.
    """
    filtered = dataframe.copy()
    
    if filter_config.get('tipo_deposito'):
        filtered = filtered[
            filtered['tipo_deposito'] == filter_config['tipo_deposito']
        ]
    
    if filter_config.get('fecha'):
        filtered = filtered[
            filtered[COLUMN_NAMES['fecha']] == filter_config['fecha']
        ]
    
    if filter_config.get('tipo_entidad'):
        tipos = filter_config['tipo_entidad']
        if tipos and len(tipos) > 0:
            filtered = filtered[
                filtered[COLUMN_NAMES['tipo_entidad']].isin(tipos)
            ]
    
    if filter_config.get('entidad'):
        entidades = filter_config['entidad']
        if entidades and len(entidades) > 0:
            filtered = filtered[
                filtered[COLUMN_NAMES['nombre_entidad']].isin(entidades)
            ]
    
    if filter_config.get('producto'):
        productos = filter_config['producto']
        if productos and len(productos) > 0:
            filtered = filtered[
                filtered['producto'].isin(productos)
            ]
    
    if filter_config.get('plazo'):
        plazos = filter_config['plazo']
        if plazos and len(plazos) > 0:
            filtered = filtered[
                filtered[COLUMN_NAMES['descripcion']].isin(plazos)
            ]
    
    if filter_config.get('tipo_cuenta_ahorro'):
        tipos_cuenta = filter_config['tipo_cuenta_ahorro']
        if tipos_cuenta and len(tipos_cuenta) > 0:
            filtered = filtered[
                filtered['tipo_cuenta_ahorro'].isin(tipos_cuenta)
            ]
    
    if filter_config.get('tipo_producto'):
        tipos_producto = filter_config['tipo_producto']
        if tipos_producto and len(tipos_producto) > 0:
            filtered = filtered[
                filtered['tipo_producto_filtro'].isin(tipos_producto)
            ]
    
    return filtered

def calculate_market_share_over_time(dataframe, min_entities_threshold=2):
    """
    Calculates each entity's market share over time.
    Only includes dates where a minimum number of entities have data.
    
    Parameters:
        dataframe (pd.DataFrame): Input data
        min_entities_threshold (int): Minimum entities required per date
        
    Returns:
        pd.DataFrame: DataFrame with fecha, entidad, monto, porcentaje
    """
    grouped = (
        dataframe
        .groupby([COLUMN_NAMES['fecha'], COLUMN_NAMES['nombre_entidad']])
        [COLUMN_NAMES['monto']]
        .sum()
        .reset_index()
    )
    
    entities_per_date = (
        grouped
        .groupby(COLUMN_NAMES['fecha'])
        [COLUMN_NAMES['nombre_entidad']]
        .count()
        .reset_index()
        .rename(columns={COLUMN_NAMES['nombre_entidad']: 'num_entities'})
    )
    
    grouped = grouped.merge(
        entities_per_date,
        on=COLUMN_NAMES['fecha'],
        how='left'
    )
    
    grouped = grouped[grouped['num_entities'] >= min_entities_threshold]
    
    total_by_date = (
        grouped
        .groupby(COLUMN_NAMES['fecha'])
        [COLUMN_NAMES['monto']]
        .transform('sum')
    )
    
    grouped['porcentaje'] = (grouped[COLUMN_NAMES['monto']] / total_by_date) * 100
    
    grouped = grouped.drop(columns=['num_entities'])
    
    return grouped


def get_date_range_with_complete_data(dataframe, selected_entities):
    """
    Finds the date range where all selected entities have data.
    
    Parameters:
        dataframe (pd.DataFrame): Full dataset
        selected_entities (list): List of entity names
        
    Returns:
        tuple: (min_date, max_date) or (None, None) if no overlap
    """
    entity_date_ranges = []
    
    for entity in selected_entities:
        entity_data = dataframe[
            dataframe[COLUMN_NAMES['nombre_entidad']] == entity
        ]
        if not entity_data.empty:
            min_date = entity_data[COLUMN_NAMES['fecha']].min()
            max_date = entity_data[COLUMN_NAMES['fecha']].max()
            entity_date_ranges.append((min_date, max_date))
    
    if not entity_date_ranges:
        return None, None
    
    common_start = max(dr[0] for dr in entity_date_ranges)
    common_end = min(dr[1] for dr in entity_date_ranges)
    
    if common_start > common_end:
        return None, None
    
    return common_start, common_end


def clean_data_for_visualization(dataframe, selected_entities):
    """
    Cleans data to ensure consistent date range across all entities.
    
    Parameters:
        dataframe (pd.DataFrame): Filtered dataset
        selected_entities (list): Selected entity names
        
    Returns:
        pd.DataFrame: Cleaned dataset with consistent dates
    """
    common_start, common_end = get_date_range_with_complete_data(
        dataframe, 
        selected_entities
    )
    
    if common_start is None:
        return dataframe
    
    mask = (
        (dataframe[COLUMN_NAMES['fecha']] >= common_start) &
        (dataframe[COLUMN_NAMES['fecha']] <= common_end)
    )
    
    return dataframe[mask]


def get_top_entities_overall(dataframe, top_n=6):
    """
    Gets the top N entities by total amount across all dates.
    Used to limit the number of lines in the chart.
    
    Returns:
        list: List of top entity names
    """
    top_entities = (
        dataframe
        .groupby(COLUMN_NAMES['nombre_entidad'])
        [COLUMN_NAMES['monto']]
        .sum()
        .nlargest(top_n)
        .index
        .tolist()
    )
    
    return top_entities

