"""
Trend analysis page for market share change detection.
Shows diverging bar charts with statistical thresholds for each product type.
"""

import streamlit as st
import pandas as pd
from config.constants import COLUMN_NAMES, PRODUCT_TYPE_NAMES, UCA_TO_PRODUCT_TYPE
from core.trend_analysis import (
    calculate_change_between_dates,
    calculate_statistical_thresholds,
    get_default_period_dates,
    calculate_period_label,
    classify_change_severity
)
from core.aggregators import apply_filters
from components.filters import (
    render_date_range_filter,
    apply_date_range_filter,
    render_entity_type_filter,
    build_filter_configuration
)
from components.charts import create_diverging_bar_chart, create_threshold_summary_table


def render_trend_analysis_page(full_dataset):
    """
    Renders the trend analysis page with change detection charts.
    Shows horizontal diverging bar charts for each product type.
    """
    st.header("Análisis de Tendencias de Mercado")
    
    st.markdown("""
    Este análisis identifica qué entidades están ganando o perdiendo participación de mercado
    de manera significativa. Los umbrales estadísticos (±2σ) ayudan a distinguir cambios
    normales de cambios que requieren atención.
    """)
    
    # Filters section
    st.subheader("Configuración del Análisis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        tipo_entidad = render_entity_type_filter(full_dataset, "trend_tipo_ent")
    
    with col2:
        # Period selection
        period_options = {
            "3 meses": 3,
            "6 meses (recomendado)": 6,
            "12 meses": 12,
            "24 meses": 24
        }
        
        selected_period_label = st.selectbox(
            "Período de análisis",
            options=list(period_options.keys()),
            index=1,  # Default to 6 months
            help="Período para calcular el cambio en participación de mercado"
        )
        
        months_back = period_options[selected_period_label]
    
    # Apply entity type filter
    filter_config = build_filter_configuration(
        tipo_deposito=None,
        fecha=None,
        tipo_entidad=tipo_entidad,
        entidad=None
    )
    
    filtered_data = apply_filters(full_dataset, filter_config)
    
    # Get default dates based on selected period
    start_date, end_date = get_default_period_dates(filtered_data, months_back)
    
    if start_date is None or end_date is None:
        st.error("No hay suficientes datos para el período seleccionado.")
        return
    
    # Show selected period
    period_label = calculate_period_label(start_date, end_date)
    st.info(f"Analizando cambios desde {start_date.strftime('%d/%m/%Y')} hasta {end_date.strftime('%d/%m/%Y')}")
    
    # Allow custom date selection
    with st.expander("Personalizar fechas de análisis"):
        col1, col2 = st.columns(2)
        
        available_dates = sorted(filtered_data[COLUMN_NAMES['fecha']].unique())
        
        with col1:
            custom_start = st.selectbox(
                "Fecha inicial",
                options=available_dates,
                index=available_dates.index(start_date) if start_date in available_dates else 0,
                format_func=lambda x: x.strftime('%d/%m/%Y'),
                key="trend_custom_start"
            )
        
        with col2:
            available_end_dates = [d for d in available_dates if d >= custom_start]
            custom_end = st.selectbox(
                "Fecha final",
                options=available_end_dates,
                index=len(available_end_dates) - 1,
                format_func=lambda x: x.strftime('%d/%m/%Y'),
                key="trend_custom_end"
            )
        
        if st.button("Aplicar fechas personalizadas"):
            start_date = custom_start
            end_date = custom_end
            period_label = calculate_period_label(start_date, end_date)
            st.rerun()
    
    st.markdown("---")
    
    # Get all unique product types in the data
    product_types = sorted(filtered_data['tipo_producto_filtro'].dropna().unique().tolist())
    
    if not product_types:
        st.warning("No hay productos disponibles para análisis con los filtros seleccionados.")
        return
    
    # Analysis section
    st.subheader("Análisis por Producto")
    
    # Create tabs for each product type
    tab_labels = [PRODUCT_TYPE_NAMES.get(pt, pt) for pt in product_types]
    tabs = st.tabs(tab_labels)
    
    for tab, product_type, product_label in zip(tabs, product_types, tab_labels):
        with tab:
            render_product_trend_analysis(
                filtered_data,
                start_date,
                end_date,
                product_type,
                product_label,
                period_label
            )


def render_product_trend_analysis(dataframe, start_date, end_date, 
                                  product_type, product_label, period_label):
    """
    Renders trend analysis for a specific product type.
    
    Parameters:
        dataframe (pd.DataFrame): Filtered dataset
        start_date (datetime): Start date for analysis
        end_date (datetime): End date for analysis
        product_type (str): Product type code (e.g., 'CDT', 'CDAT')
        product_label (str): Display name for product
        period_label (str): Human-readable period description
    """
    # Calculate changes for this product
    changes_df = calculate_change_between_dates(
        dataframe,
        start_date,
        end_date,
        product_filter=product_type
    )
    
    if changes_df.empty:
        st.warning(f"No hay datos suficientes para analizar {product_label} en el período seleccionado.")
        return
    
    # Calculate statistical thresholds
    thresholds = calculate_statistical_thresholds(
        changes_df['change_pp'],
        num_std_devs=2
    )
    
    # Display summary metrics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Cambio Promedio del Mercado",
            f"{thresholds['mean']:+.2f} pp"
        )
    
    with col2:
        st.metric(
            "Desviación Estándar",
            f"{thresholds['std_dev']:.2f} pp"
        )
    
    with col3:
        # Count entities with critical changes
        critical_count = sum(
            (changes_df['change_pp'] > thresholds['critical_positive']) |
            (changes_df['change_pp'] < thresholds['critical_negative'])
        )
        st.metric(
            "Cambios Críticos Detectados",
            critical_count
        )
    
    with col4:
        # Identify entity with largest absolute change
        max_change_idx = changes_df['change_pp'].abs().idxmax()
        max_change_entity = changes_df.loc[max_change_idx, 'entity_name']
        max_change_value = changes_df.loc[max_change_idx, 'change_pp']
        st.metric(
            "Mayor Cambio Absoluto",
            max_change_entity,
            f"{max_change_value:+.2f} pp"
        )
    
    # Create and display the diverging bar chart
    st.subheader(f"Cambio en Participación - {product_label}")
    
    chart = create_diverging_bar_chart(
        changes_df,
        thresholds,
        product_label,
        period_label
    )
    
    st.plotly_chart(chart, use_container_width=True)
    
    # Display threshold reference table
    with st.expander("Ver umbrales estadísticos calculados"):
        threshold_table = create_threshold_summary_table(thresholds)
        st.plotly_chart(threshold_table, use_container_width=True)
    
    # Display detailed data table
    with st.expander("Ver datos detallados"):
        # Prepare display dataframe
        display_df = changes_df.copy()
        
        # Add classification information
        classifications = []
        for change in display_df['change_pp']:
            classification = classify_change_severity(change, thresholds)
            classifications.append({
                'Estado': classification['description'],
                'Z-Score': f"{classification['z_score']:.2f}σ"
            })
        
        classification_df = pd.DataFrame(classifications)
        display_df = pd.concat([display_df, classification_df], axis=1)
        
        # Rename columns for display
        display_df = display_df.rename(columns={
            'entity_name': 'Entidad',
            'initial_share': 'Participación Inicial (%)',
            'final_share': 'Participación Final (%)',
            'change_pp': 'Cambio (pp)',
            'change_relative': 'Cambio Relativo (%)'
        })
        
        # Round numeric columns
        numeric_columns = [
            'Participación Inicial (%)',
            'Participación Final (%)',
            'Cambio (pp)',
            'Cambio Relativo (%)'
        ]
        for col in numeric_columns:
            display_df[col] = display_df[col].round(2)
        
        # Sort by change magnitude
        display_df = display_df.sort_values('Cambio (pp)', ascending=False)
        
        st.dataframe(
            display_df,
            use_container_width=True,
            height=400,
            hide_index=True
        )
        
        # Download button
        csv_data = display_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label="Descargar análisis como CSV",
            data=csv_data,
            file_name=f"analisis_tendencias_{product_type}_{start_date.strftime('%Y%m%d')}_{end_date.strftime('%Y%m%d')}.csv",
            mime='text/csv'
        )
    
    # Key insights section
    st.subheader("Insights Principales")
    
    # Identify entities with critical changes
    critical_growth = changes_df[
        changes_df['change_pp'] > thresholds['critical_positive']
    ].sort_values('change_pp', ascending=False)
    
    critical_decline = changes_df[
        changes_df['change_pp'] < thresholds['critical_negative']
    ].sort_values('change_pp')
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Amenazas Competitivas (Crecimiento Crítico)**")
        if not critical_growth.empty:
            for _, row in critical_growth.iterrows():
                classification = classify_change_severity(row['change_pp'], thresholds)
                st.error(
                    f"**{row['entity_name']}**: {row['change_pp']:+.2f} pp "
                    f"({row['initial_share']:.2f}% → {row['final_share']:.2f}%)"
                )
        else:
            st.success("No se detectaron crecimientos críticos en este período.")
    
    with col2:
        st.markdown("**Caídas Críticas (Requieren Atención)**")
        if not critical_decline.empty:
            for _, row in critical_decline.iterrows():
                classification = classify_change_severity(row['change_pp'], thresholds)
                st.error(
                    f"**{row['entity_name']}**: {row['change_pp']:+.2f} pp "
                    f"({row['initial_share']:.2f}% → {row['final_share']:.2f}%)"
                )
        else:
            st.success("No se detectaron caídas críticas en este período.")