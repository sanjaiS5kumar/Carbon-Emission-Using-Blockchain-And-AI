"""
Helper utilities for data processing
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def load_dataset(file_path):
    """
    Load dataset from various formats

    Args:
        file_path: Path to dataset file

    Returns:
        Pandas DataFrame
    """
    if file_path.endswith('.csv'):
        return pd.read_csv(file_path)
    elif file_path.endswith('.xlsx') or file_path.endswith('.xls'):
        return pd.read_excel(file_path)
    elif file_path.endswith('.json'):
        return pd.read_json(file_path)
    else:
        raise ValueError(f"Unsupported file format: {file_path}")


def generate_date_range(start_date, months):
    """
    Generate date range for predictions

    Args:
        start_date: Starting date
        months: Number of months

    Returns:
        List of dates
    """
    dates = []
    current = datetime.strptime(start_date, '%Y-%m-%d') if isinstance(start_date, str) else start_date

    for i in range(months):
        dates.append(current + timedelta(days=30 * i))

    return dates


def calculate_statistics(data):
    """
    Calculate statistical metrics

    Args:
        data: List or array of numbers

    Returns:
        Dictionary of statistics
    """
    arr = np.array(data)

    return {
        'mean': float(np.mean(arr)),
        'median': float(np.median(arr)),
        'std': float(np.std(arr)),
        'min': float(np.min(arr)),
        'max': float(np.max(arr)),
        'sum': float(np.sum(arr))
    }


def format_carbon_value(value):
    """
    Format carbon emission value for display

    Args:
        value: Carbon emission value in kg

    Returns:
        Formatted string
    """
    if value >= 1000000:
        return f"{value / 1000000:.2f} tonnes"
    elif value >= 1000:
        return f"{value / 1000:.2f} kg"
    else:
        return f"{value:.2f} g"

