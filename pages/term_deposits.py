"""
Term deposits page logic.
"""

import streamlit as st
from config.constants import COLUMN_NAMES
from core.aggregators import (
    apply_filters,
    calculate_basic_metrics,
    get_top_entities_by_amount,
    get_average_rate_by_entity
)
from components.filters import (
    render_date_filter,
    render_entity_type_filter,
    render_entity_filter,
    render_product_filter,
    render_term_filter,
    build_filter_configuration
)
from components.metrics import display_metric_cards, display_no_data_message
from components.charts import create_horizontal_bar_chart, create_donut_chart


def render_term_deposits_page(full_dataset):
    """
    Renders the complete term deposits page.
    """
    st.header("Depósitos a Término")
    
    term_data = full_dataset[full_dataset['tipo_deposito'] == 'Depósito a Término']
    
    st.subheader("Filtros generales")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        fecha = render_date_filter(full_dataset, "term_fecha")
    with col2:
        tipo_entidad = render_entity_type_filter(full_dataset, "term_tipo_ent")
    with col3:
        entidad = render_entity_filter(full_dataset, "term_entidad")
    
    st.subheader("Filtros de depósitos a término")
    col1, col2 = st.columns(2)
    
    with col1:
        producto = render_product_filter(term_data, "term_producto")
    with col2:
        plazo = render_term_filter(term_data, "term_plazo")
    
    filter_config = build_filter_configuration(
        tipo_deposito='Depósito a Término',
        fecha=fecha,
        tipo_entidad=tipo_entidad,
        entidad=entidad,
        producto=producto,
        plazo=plazo
    )
    
    filtered_data = apply_filters(full_dataset, filter_config)
    
    st.markdown("---")
    
    if filtered_data.empty:
        display_no_data_message()
        return
    
    metrics = calculate_basic_metrics(filtered_data)
    display_metric_cards(metrics)
    
    st.markdown("---")
    
    st.subheader("Tasas de captación (% E.A.) por entidad")
    st.caption("Las tasas corresponden a los promedios ponderados de los montos captados")
    
    rates_by_entity = get_average_rate_by_entity(filtered_data)
    bar_chart = create_horizontal_bar_chart(
        rates_by_entity,
        COLUMN_NAMES['nombre_entidad'],
        COLUMN_NAMES['tasa']
    )
    st.plotly_chart(bar_chart, use_container_width=True)
    
    st.subheader("10 entidades principales por monto captado")
    
    top_entities = get_top_entities_by_amount(filtered_data, top_n=10)
    donut_chart = create_donut_chart(
        top_entities,
        COLUMN_NAMES['monto'],
        COLUMN_NAMES['nombre_entidad']
    )
    st.plotly_chart(donut_chart, use_container_width=True)