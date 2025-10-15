"""
Trend analysis functions for market share evolution.
Calculates changes over time and statistical thresholds.
"""

import pandas as pd
import numpy as np
from config.constants import COLUMN_NAMES


def calculate_market_share_at_date(dataframe, date, product_filter=None):
    """
    Calculates market share percentage for each entity at a specific date.
    
    Parameters:
        dataframe (pd.DataFrame): Full dataset with all dates and entities
        date (datetime): Specific date to calculate market share
        product_filter (str or None): Product type to filter (e.g., 'CDT', 'CDAT')
                                     If None, includes all products
    
    Returns:
        pd.Series: Market share percentage indexed by entity name
                  Example: {'Grupo Aval': 32.5, 'Bancolombia': 18.9, ...}
    """
    # Filter data for the specific date
    date_data = dataframe[dataframe[COLUMN_NAMES['fecha']] == date].copy()
    
    # Apply product filter if specified
    if product_filter is not None:
        date_data = date_data[date_data['tipo_producto_filtro'] == product_filter]
    
    # Check if we have data for this date
    if date_data.empty:
        return pd.Series(dtype=float)
    
    # Calculate total amount by entity
    entity_amounts = (
        date_data
        .groupby(COLUMN_NAMES['nombre_entidad'])[COLUMN_NAMES['monto']]
        .sum()
    )
    
    # Calculate total market amount
    total_market_amount = entity_amounts.sum()
    
    # Calculate market share percentages
    if total_market_amount > 0:
        market_share_percentages = (entity_amounts / total_market_amount) * 100
    else:
        market_share_percentages = pd.Series(dtype=float)
    
    return market_share_percentages


def calculate_change_between_dates(dataframe, start_date, end_date, product_filter=None):
    """
    Calculates the change in market share between two dates for each entity.
    
    Parameters:
        dataframe (pd.DataFrame): Full dataset
        start_date (datetime): Initial date for comparison
        end_date (datetime): Final date for comparison
        product_filter (str or None): Product type to filter
    
    Returns:
        pd.DataFrame: DataFrame with columns:
                     - entity_name: name of the entity
                     - initial_share: market share at start_date
                     - final_share: market share at end_date
                     - change_pp: change in percentage points
                     - change_relative: relative change as percentage
    """
    # Get market shares at both dates
    initial_shares = calculate_market_share_at_date(
        dataframe, 
        start_date, 
        product_filter
    )
    
    final_shares = calculate_market_share_at_date(
        dataframe, 
        end_date, 
        product_filter
    )
    
    # Find common entities present in both dates
    common_entities = initial_shares.index.intersection(final_shares.index)
    
    # Build results dataframe
    results = []
    for entity in common_entities:
        initial_value = initial_shares[entity]
        final_value = final_shares[entity]
        change_absolute = final_value - initial_value
        
        # Calculate relative change (avoid division by zero)
        if initial_value > 0:
            change_relative_pct = (change_absolute / initial_value) * 100
        else:
            change_relative_pct = 0
        
        results.append({
            'entity_name': entity,
            'initial_share': initial_value,
            'final_share': final_value,
            'change_pp': change_absolute,
            'change_relative': change_relative_pct
        })
    
    return pd.DataFrame(results)


def calculate_statistical_thresholds(changes_series, num_std_devs=2):
    """
    Calculates statistical thresholds for market share changes.
    Uses mean and standard deviation to identify significant changes.
    
    Parameters:
        changes_series (pd.Series or array-like): Series of change values in pp
        num_std_devs (float): Number of standard deviations for thresholds
                             Default is 2 (95% confidence interval)
    
    Returns:
        dict: Dictionary with threshold values:
            - mean: average change across all entities
            - std_dev: standard deviation of changes
            - critical_positive: upper threshold (mean + num_std_devs * std)
            - alert_positive: moderate upper threshold (mean + 1 * std)
            - alert_negative: moderate lower threshold (mean - 1 * std)
            - critical_negative: lower threshold (mean - num_std_devs * std)
    """
    # Convert to numpy array for calculations
    changes_array = np.array(changes_series)
    
    # Remove any NaN values
    changes_array = changes_array[~np.isnan(changes_array)]
    
    # Check if we have enough data
    if len(changes_array) < 2:
        # Return zeros if insufficient data
        return {
            'mean': 0,
            'std_dev': 0,
            'critical_positive': 0,
            'alert_positive': 0,
            'alert_negative': 0,
            'critical_negative': 0
        }
    
    # Calculate statistics
    mean_change = np.mean(changes_array)
    std_dev_change = np.std(changes_array, ddof=1)  # Sample standard deviation
    
    # Calculate threshold values
    thresholds = {
        'mean': mean_change,
        'std_dev': std_dev_change,
        'critical_positive': mean_change + (num_std_devs * std_dev_change),
        'alert_positive': mean_change + (1 * std_dev_change),
        'alert_negative': mean_change - (1 * std_dev_change),
        'critical_negative': mean_change - (num_std_devs * std_dev_change)
    }
    
    return thresholds


def classify_change_severity(change_value, thresholds):
    """
    Classifies the severity of a market share change based on thresholds.
    
    Parameters:
        change_value (float): Change in percentage points
        thresholds (dict): Dictionary with threshold values from calculate_statistical_thresholds
    
    Returns:
        dict: Dictionary with:
            - severity: One of ['critical_growth', 'alert_growth', 'normal', 
                               'alert_decline', 'critical_decline']
            - color: Recommended color for visualization
            - z_score: Number of standard deviations from mean
            - description: Human-readable description
    """
    # Calculate z-score (number of standard deviations from mean)
    if thresholds['std_dev'] > 0:
        z_score = (change_value - thresholds['mean']) / thresholds['std_dev']
    else:
        z_score = 0
    
    # Classify based on thresholds
    if change_value > thresholds['critical_positive']:
        return {
            'severity': 'critical_growth',
            'color': '#d62728',  # Red
            'z_score': z_score,
            'description': 'Crecimiento crítico - Amenaza competitiva severa'
        }
    
    elif change_value > thresholds['alert_positive']:
        return {
            'severity': 'alert_growth',
            'color': '#ff7f0e',  # Orange
            'z_score': z_score,
            'description': 'Crecimiento notable - Requiere monitoreo'
        }
    
    elif change_value < thresholds['critical_negative']:
        return {
            'severity': 'critical_decline',
            'color': '#8b0000',  # Dark red
            'z_score': z_score,
            'description': 'Caída crítica - Requiere acción inmediata'
        }
    
    elif change_value < thresholds['alert_negative']:
        return {
            'severity': 'alert_decline',
            'color': '#ffa500',  # Yellow/Orange
            'z_score': z_score,
            'description': 'Caída notable - Advertencia'
        }
    
    else:
        return {
            'severity': 'normal',
            'color': '#2ca02c',  # Green
            'z_score': z_score,
            'description': 'Variación normal - Dentro de rango esperado'
        }


def get_default_period_dates(dataframe, months_back=6):
    """
    Gets default start and end dates for analysis based on most recent data.
    
    Parameters:
        dataframe (pd.DataFrame): Dataset with date column
        months_back (int): Number of months to look back from most recent date
                          Default is 6 months
    
    Returns:
        tuple: (start_date, end_date) both as datetime objects
               Returns (None, None) if insufficient data
    """
    # Get all available dates
    available_dates = sorted(dataframe[COLUMN_NAMES['fecha']].unique())
    
    if len(available_dates) < 2:
        return None, None
    
    # Get the most recent date
    end_date = available_dates[-1]
    
    # Calculate start date (approximately months_back months earlier)
    # Find the date closest to months_back months ago
    target_start = end_date - pd.DateOffset(months=months_back)
    
    # Find the closest actual date in the dataset
    dates_before_target = [d for d in available_dates if d <= target_start]
    
    if dates_before_target:
        start_date = dates_before_target[-1]
    else:
        # If no dates before target, use the oldest available date
        start_date = available_dates[0]
    
    return start_date, end_date


def calculate_period_label(start_date, end_date):
    """
    Creates a human-readable label for the analysis period.
    
    Parameters:
        start_date (datetime): Start date
        end_date (datetime): End date
    
    Returns:
        str: Formatted label like "6 meses (Abr 2024 - Oct 2024)"
    """
    # Calculate number of months between dates
    months_diff = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month)
    
    # Format dates
    start_formatted = start_date.strftime('%b %Y')
    end_formatted = end_date.strftime('%b %Y')
    
    # Create label
    if months_diff == 1:
        label = f"1 mes ({start_formatted} - {end_formatted})"
    else:
        label = f"{months_diff} meses ({start_formatted} - {end_formatted})"
    
    return label