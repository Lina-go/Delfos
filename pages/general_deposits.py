"""
General deposits page with product type filter.
"""

import streamlit as st
from config.constants import COLUMN_NAMES
from core.aggregators import (
    apply_filters,
    calculate_basic_metrics,
    calculate_market_share_over_time,
    get_date_range_with_complete_data,
    clean_data_for_visualization
)
from components.filters import (
    render_date_range_filter,
    apply_date_range_filter,
    render_entity_type_filter,
    render_product_type_filter,
    build_filter_configuration
)
from components.metrics import display_metric_cards, display_no_data_message
from components.charts import create_market_share_line_chart


def initialize_entity_selection(available_entities):
    """
    Initializes session state for entity selection if not exists.
    """
    if 'general_entities_selection' not in st.session_state:
        st.session_state.general_entities_selection = available_entities[:6]


def render_general_deposits_page(full_dataset):
    """
    Renders the general deposits page with market share evolution.
    """
    st.header("Depósitos en General")
    
    st.subheader("Filtros")
    
    col1, col2 = st.columns(2)
    
    with col1:
        tipo_entidad = render_entity_type_filter(full_dataset, "general_tipo_ent")
    
    with col2:
        tipo_producto = render_product_type_filter(full_dataset, "general_tipo_prod")
    
    start_date, end_date = render_date_range_filter(full_dataset, "general")
    
    filter_config = build_filter_configuration(
        tipo_deposito=None,
        fecha=None,
        tipo_entidad=tipo_entidad,
        entidad=None,
        tipo_producto=tipo_producto
    )
    
    filtered_data = apply_filters(full_dataset, filter_config)
    filtered_data = apply_date_range_filter(filtered_data, start_date, end_date)
    
    st.markdown("---")
    
    if filtered_data.empty:
        display_no_data_message()
        return
    
    metrics = calculate_basic_metrics(filtered_data)
    display_metric_cards(metrics)
    
    st.markdown("---")
    
    st.subheader("Evolución de participación de mercado")
    st.caption(
        f"Porcentaje de participación de cada entidad del {start_date.strftime('%d/%m/%Y')} "
        f"al {end_date.strftime('%d/%m/%Y')}"
    )
    
    entities_by_amount = (
        filtered_data
        .groupby(COLUMN_NAMES['nombre_entidad'])[COLUMN_NAMES['monto']]
        .sum()
        .sort_values(ascending=False)
    )
    
    available_entities = entities_by_amount.index.tolist()
    total_entities = len(available_entities)
    
    initialize_entity_selection(available_entities)
    
    col1, col2 = st.columns([3, 1])
    
    with col2:
        st.write("")
        st.write("")
        
        st.caption(f"Total disponible: {total_entities}")
        
        if st.button("Top 5", key="general_top5", use_container_width=True):
            st.session_state.general_entities_selection = available_entities[:5]
            st.rerun()
        
        if st.button("Top 10", key="general_top10", use_container_width=True):
            st.session_state.general_entities_selection = available_entities[:10]
            st.rerun()
        
        if st.button("Top 15", key="general_top15", use_container_width=True):
            st.session_state.general_entities_selection = available_entities[:15]
            st.rerun()
        
        if st.button("Todas", key="general_all", use_container_width=True):
            st.session_state.general_entities_selection = available_entities
            st.rerun()
        
        if st.button("Limpiar", key="general_clear", use_container_width=True):
            st.session_state.general_entities_selection = []
            st.rerun()
    
    with col1:
        selected_entities = st.multiselect(
            "Seleccione las entidades a visualizar en el gráfico",
            options=available_entities,
            default=st.session_state.general_entities_selection,
            key="general_multiselect",
            help="Las entidades están ordenadas por monto total de mayor a menor"
        )
        
        st.session_state.general_entities_selection = selected_entities
    
    if not selected_entities:
        st.info("Por favor, seleccione al menos una entidad para visualizar el gráfico.")
        return
    
    if len(selected_entities) > 20:
        st.warning(
            f"Ha seleccionado {len(selected_entities)} entidades. "
            "El gráfico puede ser difícil de leer con muchas líneas. "
            "Considere reducir la selección para mejor visualización."
        )
    
    data_for_chart = filtered_data[
        filtered_data[COLUMN_NAMES['nombre_entidad']].isin(selected_entities)
    ]
    
    data_for_chart = clean_data_for_visualization(data_for_chart, selected_entities)
    
    if data_for_chart.empty:
        st.warning(
            "Las entidades seleccionadas no tienen datos en fechas comunes. "
            "Por favor, seleccione entidades con rangos de fechas superpuestos."
        )
        return
    
    common_start, common_end = get_date_range_with_complete_data(
        data_for_chart,
        selected_entities
    )
    
    if common_start and common_end:
        st.info(
            f"Mostrando datos desde {common_start.strftime('%d/%m/%Y')} "
            f"hasta {common_end.strftime('%d/%m/%Y')} "
            f"({len(selected_entities)} entidades seleccionadas)"
        )
    
    market_share_data = calculate_market_share_over_time(data_for_chart)
    
    if market_share_data.empty:
        st.warning("No hay suficientes datos para calcular participación de mercado.")
        return
    
    line_chart = create_market_share_line_chart(
        market_share_data,
        top_n=len(selected_entities)
    )
    st.plotly_chart(line_chart, use_container_width=True)
    
    st.markdown("---")
    
    with st.expander("Ver tabla de datos detallada"):
        display_data = market_share_data.pivot(
            index=COLUMN_NAMES['fecha'],
            columns=COLUMN_NAMES['nombre_entidad'],
            values='porcentaje'
        ).round(2)
        
        display_data.index = display_data.index.strftime('%d/%m/%Y')
        
        st.dataframe(
            display_data,
            use_container_width=True,
            height=400
        )
        
        csv_data = display_data.to_csv().encode('utf-8')
        st.download_button(
            label="Descargar datos como CSV",
            data=csv_data,
            file_name=f"participacion_mercado_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv",
            mime='text/csv'
        )