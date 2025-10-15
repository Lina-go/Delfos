"""
Chart creation functions using Plotly.
"""

import plotly.express as px
import plotly.graph_objects as go
import plotly.graph_objects as go
from config.constants import COLUMN_NAMES

def create_horizontal_bar_chart(dataframe, entity_col, rate_col):
    """
    Creates horizontal bar chart of rates by entity.
    """
    figure = go.Figure()
    
    figure.add_trace(go.Bar(
        x=dataframe[rate_col],
        y=dataframe[entity_col],
        orientation='h',
        text=dataframe[rate_col].round(2),
        texttemplate='%{text}',
        textposition='outside',
        marker=dict(color='#1f77b4'),
        hovertemplate='<b>%{y}</b><br>Tasa: %{x:.2f}%<extra></extra>'
    ))
    
    figure.update_layout(
        xaxis_title='Tasa de Interés (% E.A.)',
        yaxis_title='Entidad',
        template='plotly_white',
        height=max(600, len(dataframe) * 20),
        showlegend=False,
        margin=dict(l=200, r=100, t=50, b=50)
    )
    
    return figure


def create_donut_chart(dataframe, values_col, names_col):
    """
    Creates donut chart for top entities.
    """
    figure = px.pie(
        dataframe,
        values=values_col,
        names=names_col,
        hole=0.4
    )
    
    figure.update_layout(
        template='plotly_white',
        height=500,
        showlegend=True,
        legend=dict(
            orientation="v",
            yanchor="middle",
            y=0.5,
            xanchor="left",
            x=1.02
        )
    )
    
    figure.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>Monto: $%{value:,.0f}<br>%{percent}<extra></extra>'
    )
    
    return figure

def create_market_share_line_chart(dataframe, top_n=6):
    """
    Creates line chart showing market share evolution over time.
    Shows only top N entities to avoid overcrowding.
    
    Parameters:
        dataframe (pd.DataFrame): Data with fecha, entidad, and porcentaje columns
        top_n (int): Number of top entities to display
        
    Returns:
        plotly.graph_objects.Figure: Line chart
    """
    figure = go.Figure()
    
    entities = dataframe[COLUMN_NAMES['nombre_entidad']].unique()
    
    colors = [
        '#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b',
        '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'
    ]
    
    for idx, entity in enumerate(entities):
        entity_data = dataframe[
            dataframe[COLUMN_NAMES['nombre_entidad']] == entity
        ].sort_values(COLUMN_NAMES['fecha'])
        
        figure.add_trace(go.Scatter(
            x=entity_data[COLUMN_NAMES['fecha']],
            y=entity_data['porcentaje'],
            mode='lines',
            name=entity,
            line=dict(width=2, color=colors[idx % len(colors)]),
            hovertemplate='<b>%{fullData.name}</b><br>Fecha: %{x|%d/%m/%Y}<br>Participación: %{y:.2f}%<extra></extra>'
        ))
    
    figure.update_layout(
        xaxis_title='Fecha',
        yaxis_title='Porcentaje de Participación (%)',
        template='plotly_white',
        height=600,
        hovermode='x unified',
        legend=dict(
            orientation="v",
            yanchor="top",
            y=1,
            xanchor="left",
            x=1.02
        ),
        margin=dict(r=200),
        xaxis=dict(
            showgrid=True,
            gridcolor='lightgray'
        ),
        yaxis=dict(
            showgrid=True,
            gridcolor='lightgray',
            range=[0, max(100, dataframe['porcentaje'].max() * 1.1)]
        )
    )
    
    return figure

def create_diverging_bar_chart(changes_dataframe, thresholds, product_name, period_label):
    """
    Creates a horizontal diverging bar chart showing market share changes.
    Bars extend left (negative) for decreases and right (positive) for increases.
    
    Parameters:
        changes_dataframe (pd.DataFrame): DataFrame with columns:
                                         - entity_name
                                         - change_pp (change in percentage points)
                                         - initial_share
                                         - final_share
        thresholds (dict): Statistical thresholds from calculate_statistical_thresholds
        product_name (str): Name of the product being analyzed
        period_label (str): Human-readable period label (e.g., "6 meses (Abr-Oct 2024)")
    
    Returns:
        plotly.graph_objects.Figure: Configured horizontal bar chart
    """
    from core.trend_analysis import classify_change_severity
    
    # Sort by change value for better visualization (largest changes first)
    df_sorted = changes_dataframe.sort_values('change_pp', ascending=True).copy()
    
    # Classify each change and get colors
    colors = []
    severity_labels = []
    for change in df_sorted['change_pp']:
        classification = classify_change_severity(change, thresholds)
        colors.append(classification['color'])
        severity_labels.append(classification['description'])
    
    # Create the figure
    figure = go.Figure()
    
    # Add the horizontal bars
    figure.add_trace(go.Bar(
        y=df_sorted['entity_name'],
        x=df_sorted['change_pp'],
        orientation='h',
        marker=dict(
            color=colors,
            line=dict(color='white', width=0.5)
        ),
        text=df_sorted['change_pp'].round(2),
        texttemplate='%{text:+.2f}pp',
        textposition='outside',
        hovertemplate=(
            '<b>%{y}</b><br>' +
            'Participación inicial: %{customdata[0]:.2f}%<br>' +
            'Participación final: %{customdata[1]:.2f}%<br>' +
            'Cambio: %{x:+.2f} puntos porcentuales<br>' +
            'Estado: %{customdata[2]}<br>' +
            '<extra></extra>'
        ),
        customdata=df_sorted[['initial_share', 'final_share']].assign(
            severity=severity_labels
        ).values
    ))
    
    # Add vertical line at x=0 (no change line)
    figure.add_vline(
        x=0,
        line=dict(color='black', width=2),
        layer='below'
    )
    
    # Add threshold lines
    # Critical positive threshold (right side)
    figure.add_vline(
        x=thresholds['critical_positive'],
        line=dict(color='red', width=1.5, dash='dash'),
        annotation_text='Umbral crítico +',
        annotation_position='top',
        layer='below'
    )
    
    # Critical negative threshold (left side)
    figure.add_vline(
        x=thresholds['critical_negative'],
        line=dict(color='red', width=1.5, dash='dash'),
        annotation_text='Umbral crítico -',
        annotation_position='top',
        layer='below'
    )
    
    # Add shaded zones
    # Critical growth zone (right, red)
    max_x = df_sorted['change_pp'].max()
    if max_x > thresholds['critical_positive']:
        figure.add_vrect(
            x0=thresholds['critical_positive'],
            x1=max_x * 1.1,  # Extend slightly beyond max value
            fillcolor='red',
            opacity=0.1,
            layer='below',
            line_width=0
        )
    
    # Critical decline zone (left, red)
    min_x = df_sorted['change_pp'].min()
    if min_x < thresholds['critical_negative']:
        figure.add_vrect(
            x0=min_x * 1.1,  # Extend slightly beyond min value
            x1=thresholds['critical_negative'],
            fillcolor='red',
            opacity=0.1,
            layer='below',
            line_width=0
        )
    
    # Normal zone (green, between alert thresholds)
    figure.add_vrect(
        x0=thresholds['alert_negative'],
        x1=thresholds['alert_positive'],
        fillcolor='green',
        opacity=0.05,
        layer='below',
        line_width=0
    )
    
    # Configure layout
    figure.update_layout(
        title=dict(
            text=f'Cambio en Participación de Mercado - {product_name}<br>' +
                 f'<sub>Período: {period_label}</sub>',
            x=0.5,
            xanchor='center'
        ),
        xaxis=dict(
            title='Cambio en Participación (puntos porcentuales)',
            showgrid=True,
            gridcolor='lightgray',
            zeroline=True,
            zerolinecolor='black',
            zerolinewidth=2
        ),
        yaxis=dict(
            title='Entidad',
            showgrid=False
        ),
        template='plotly_white',
        height=max(500, len(df_sorted) * 40),  # Dynamic height based on number of entities
        showlegend=False,
        margin=dict(l=200, r=100, t=100, b=100)
    )
    
    return figure


def create_threshold_summary_table(thresholds):
    """
    Creates a Plotly table showing the calculated thresholds.
    Useful for displaying alongside the diverging bar chart.
    
    Parameters:
        thresholds (dict): Threshold values from calculate_statistical_thresholds
    
    Returns:
        plotly.graph_objects.Figure: Table figure
    """
    # Prepare data for table
    labels = [
        'Media del Mercado',
        'Desviación Estándar',
        'Umbral Crítico Positivo (+2σ)',
        'Umbral Alerta Positivo (+1σ)',
        'Umbral Alerta Negativo (-1σ)',
        'Umbral Crítico Negativo (-2σ)'
    ]
    
    values = [
        f"{thresholds['mean']:+.2f} pp",
        f"{thresholds['std_dev']:.2f} pp",
        f"{thresholds['critical_positive']:+.2f} pp",
        f"{thresholds['alert_positive']:+.2f} pp",
        f"{thresholds['alert_negative']:+.2f} pp",
        f"{thresholds['critical_negative']:+.2f} pp"
    ]
    
    interpretations = [
        'Cambio promedio en el mercado',
        'Medida de volatilidad típica',
        'Crecimiento anormal - Requiere atención',
        'Crecimiento notable - Monitoreo',
        'Caída notable - Advertencia',
        'Caída anormal - Acción inmediata'
    ]
    
    # Create table
    figure = go.Figure(data=[go.Table(
        header=dict(
            values=['<b>Métrica</b>', '<b>Valor</b>', '<b>Interpretación</b>'],
            fill_color='paleturquoise',
            align='left',
            font=dict(size=12, color='black')
        ),
        cells=dict(
            values=[labels, values, interpretations],
            fill_color='lavender',
            align='left',
            font=dict(size=11)
        )
    )])
    
    figure.update_layout(
        title='Umbrales Estadísticos Calculados',
        height=300,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    return figure