"""
Metric display components.
"""

import streamlit as st


def display_metric_cards(metrics):
    """
    Displays a row of metric cards.
    """
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Tasa Promedio", f"{metrics['tasa_promedio']:.2f}%")
    
    with col2:
        st.metric("Monto Total", f"${metrics['monto_total']/1e6:.1f}M")
    
    with col3:
        st.metric("Número de Entidades", f"{metrics['num_entidades']}")
    
    with col4:
        st.metric("Registros", f"{metrics['num_registros']}")


def display_no_data_message():
    """
    Shows warning when no data matches filters.
    """
    st.warning(
        "No se encontraron datos con los filtros seleccionados. "
        "Por favor, ajuste los criterios de búsqueda."
    )