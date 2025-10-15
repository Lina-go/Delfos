"""
Filter UI components.
Each function renders a specific filter widget.
"""

import streamlit as st
from config.constants import COLUMN_NAMES, TIPO_ENTIDAD_NAMES
from datetime import datetime
from config.constants import PRODUCT_TYPE_NAMES

def render_date_filter(dataframe, key):
    """
    Renders date selection dropdown.
    """
    available_dates = sorted(
        dataframe[COLUMN_NAMES['fecha']].unique(), 
        reverse=True
    )
    return st.selectbox(
        label="Fecha",
        options=available_dates,
        format_func=lambda x: x.strftime('%d/%m/%Y'),
        key=key
    )


def render_entity_type_filter(dataframe, key):
    """
    Renders entity type multiselect.
    """
    entity_types = [
        TIPO_ENTIDAD_NAMES[code] 
        for code in sorted(dataframe[COLUMN_NAMES['tipo_entidad']].unique())
        if code in TIPO_ENTIDAD_NAMES
    ]
    
    options = ["Todos"] + entity_types
    selected = st.multiselect(
        label="Tipo de entidad",
        options=options,
        default=["Todos"],
        key=key
    )
    
    if "Todos" in selected:
        return None
    elif selected:
        reverse_map = {v: k for k, v in TIPO_ENTIDAD_NAMES.items()}
        return [reverse_map[name] for name in selected if name in reverse_map]
    else:
        return []


def render_entity_filter(dataframe, key):
    """
    Renders entity name multiselect.
    """
    entities = sorted(dataframe[COLUMN_NAMES['nombre_entidad']].unique())
    
    options = ["Todos"] + entities
    selected = st.multiselect(
        label="Entidad",
        options=options,
        default=["Todos"],
        key=key
    )
    
    if "Todos" in selected:
        return None
    elif selected:
        return selected
    else:
        return []


def render_product_filter(dataframe, key):
    """
    Renders product type multiselect for term deposits.
    """
    products = sorted(dataframe['producto'].dropna().unique().tolist())
    
    options = ["Todos"] + products
    selected = st.multiselect(
        label="Tipo de depósito a término",
        options=options,
        default=["Todos"],
        key=key
    )
    
    if "Todos" in selected:
        return None
    elif selected:
        return selected
    else:
        return []


def render_term_filter(dataframe, key):
    """
    Renders term/plazo multiselect for term deposits.
    """
    terms = sorted(dataframe[COLUMN_NAMES['descripcion']].dropna().unique().tolist())
    
    options = ["Todos"] + terms
    selected = st.multiselect(
        label="Plazo",
        options=options,
        default=["Todos"],
        key=key
    )
    
    if "Todos" in selected:
        return None
    elif selected:
        return selected
    else:
        return []


def render_savings_account_type_filter(dataframe, key):
    """
    Renders savings account type multiselect for sight deposits.
    """
    account_types = sorted(
        dataframe['tipo_cuenta_ahorro'].dropna().unique().tolist()
    )
    
    options = ["Todos"] + account_types
    selected = st.multiselect(
        label="Tipo de cuenta de ahorros",
        options=options,
        default=["Todos"],
        key=key
    )
    
    if "Todos" in selected:
        return None
    elif selected:
        return selected
    else:
        return []


def build_filter_configuration(tipo_deposito, fecha, tipo_entidad, entidad, 
                               producto=None, plazo=None, tipo_cuenta=None,
                               tipo_producto=None):
    """
    Builds filter configuration dictionary.
    """
    return {
        'tipo_deposito': tipo_deposito,
        'fecha': fecha,
        'tipo_entidad': tipo_entidad,
        'entidad': entidad,
        'producto': producto,
        'plazo': plazo,
        'tipo_cuenta_ahorro': tipo_cuenta,
        'tipo_producto': tipo_producto
    }

def render_date_range_filter(dataframe, key_prefix):
    """
    Renders date range slider with start and end date.
    
    Returns:
        tuple: (start_date, end_date)
    """
    available_dates = sorted(dataframe[COLUMN_NAMES['fecha']].unique())
    
    min_date = available_dates[0]
    max_date = available_dates[-1]
    
    col1, col2 = st.columns(2)
    
    with col1:
        start_date = st.selectbox(
            label="Fecha inicial",
            options=available_dates,
            index=0,
            format_func=lambda x: x.strftime('%d/%m/%Y'),
            key=f"{key_prefix}_start"
        )
    
    with col2:
        available_end_dates = [d for d in available_dates if d >= start_date]
        end_date = st.selectbox(
            label="Fecha final",
            options=available_end_dates,
            index=len(available_end_dates) - 1,
            format_func=lambda x: x.strftime('%d/%m/%Y'),
            key=f"{key_prefix}_end"
        )
    
    return start_date, end_date


def apply_date_range_filter(dataframe, start_date, end_date):
    """
    Filters dataframe by date range.
    """
    mask = (
        (dataframe[COLUMN_NAMES['fecha']] >= start_date) &
        (dataframe[COLUMN_NAMES['fecha']] <= end_date)
    )
    return dataframe[mask]


def render_product_type_filter(dataframe, key):
    """
    Renders product type multiselect for general deposits.
    Shows all product types available in the data.
    
    Returns:
        list or None: Selected product types, or None if "Todos" selected
    """
    available_types = sorted(
        dataframe['tipo_producto_filtro'].dropna().unique().tolist()
    )
    
    display_names = [PRODUCT_TYPE_NAMES.get(pt, pt) for pt in available_types]
    type_to_display = dict(zip(available_types, display_names))
    display_to_type = dict(zip(display_names, available_types))
    
    options = ["Todos"] + display_names
    
    selected = st.multiselect(
        label="Tipo de producto",
        options=options,
        default=["Todos"],
        key=key,
        help="Seleccione los tipos de producto a incluir en el análisis"
    )
    
    if "Todos" in selected:
        return None
    elif selected:
        return [display_to_type[name] for name in selected if name in display_to_type]
    else:
        return []