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