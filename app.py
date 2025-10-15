"""
Main application entry point.
Orchestrates page configuration and tab navigation.
"""

import streamlit as st
from core.data_loader import load_and_process_data
from pages.term_deposits import render_term_deposits_page
from pages.sight_deposits import render_sight_deposits_page
from pages.general_deposits import render_general_deposits_page
from pages.trend_analysis import render_trend_analysis_page


def configure_application():
    """
    Sets up Streamlit page configuration.
    """
    st.set_page_config(
        page_title="Tasas de Captación - Banco de la República",
        page_icon="📊",
        layout="wide",
        initial_sidebar_state="collapsed"
    )


def display_header():
    """
    Displays application header.
    """
    st.title("Dashboard de Depósitos")

def display_footer():
    """
    Displays application footer.
    """
    st.markdown("---")
    st.caption(
        "Dashboard de Tasas de Captación | "
        "Banco de la República de Colombia | 2025"
    )


@st.cache_data
def get_data():
    """
    Cached data loading function.
    """
    return load_and_process_data()


def main():
    """
    Main application orchestrator.
    """
    configure_application()
    display_header()
    
    dataset = get_data()
    
    tab1, tab2, tab3, tab4 = st.tabs([
        "DEPÓSITOS A TÉRMINO",
        "DEPÓSITOS A VISTA",
        "DEPÓSITOS EN GENERAL",
        "ANÁLISIS DE TENDENCIAS"
    ])
    
    with tab1:
        render_term_deposits_page(dataset)
    
    with tab2:
        render_sight_deposits_page(dataset)
    
    with tab3:
        render_general_deposits_page(dataset)
    
    with tab4:
        render_trend_analysis_page(dataset)
    
    display_footer()


if __name__ == "__main__":
    main()