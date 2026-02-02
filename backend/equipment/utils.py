"""
Utility functions for CSV processing and analytics.
"""
import pandas as pd
import io
import numpy as np
from typing import Tuple, Dict, List, Any


def _to_json_safe(obj):
    """Convert numpy types to native Python for JSON serialization."""
    if isinstance(obj, (np.integer, np.int64)):
        return int(obj)
    if isinstance(obj, (np.floating, np.float64)):
        return float(obj)
    if isinstance(obj, np.bool_):
        return bool(obj)
    if isinstance(obj, np.ndarray):
        return obj.tolist()
    if isinstance(obj, dict):
        return {str(k): _to_json_safe(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_to_json_safe(v) for v in obj]
    return obj


# Required columns in the CSV file
REQUIRED_COLUMNS = ['Equipment Name', 'Type', 'Flowrate', 'Pressure', 'Temperature']


def validate_csv_columns(df: pd.DataFrame) -> Tuple[bool, str]:
    """
    Validate that the DataFrame contains all required columns.
    
    Args:
        df: Pandas DataFrame from uploaded CSV
        
    Returns:
        Tuple of (is_valid, error_message)
    """
    # Normalize column names for case-insensitive comparison
    df_columns_lower = [col.strip().lower() for col in df.columns]
    
    missing = []
    for req_col in REQUIRED_COLUMNS:
        if req_col.lower() not in df_columns_lower:
            missing.append(req_col)
    
    if missing:
        return False, f"Missing required columns: {', '.join(missing)}. Required: Equipment Name, Type, Flowrate, Pressure, Temperature."
    
    return True, ""


def normalize_column_names(df: pd.DataFrame) -> pd.DataFrame:
    """
    Normalize column names to standard format.
    """
    column_mapping = {}
    for col in df.columns:
        col_lower = col.strip().lower()
        if col_lower == 'equipment name':
            column_mapping[col] = 'name'
        elif col_lower == 'type':
            column_mapping[col] = 'type'
        elif col_lower == 'flowrate':
            column_mapping[col] = 'flowrate'
        elif col_lower == 'pressure':
            column_mapping[col] = 'pressure'
        elif col_lower == 'temperature':
            column_mapping[col] = 'temperature'
    
    return df.rename(columns=column_mapping)


def safe_numeric_conversion(df: pd.DataFrame, columns: List[str]) -> pd.DataFrame:
    """
    Safely convert columns to numeric, coercing errors to NaN.
    """
    for col in columns:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')
    return df


def compute_analytics(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Compute analytics from the equipment DataFrame.
    
    Args:
        df: Normalized DataFrame with columns: name, type, flowrate, pressure, temperature
        
    Returns:
        Dictionary with computed analytics
    """
    # Normalize column names
    df = normalize_column_names(df)
    
    # Convert numeric columns safely
    numeric_cols = ['flowrate', 'pressure', 'temperature']
    df = safe_numeric_conversion(df, numeric_cols)
    
    # Compute basic statistics
    total_equipment = len(df)
    avg_flowrate = round(df['flowrate'].mean(), 2) if not df['flowrate'].isna().all() else 0.0
    avg_pressure = round(df['pressure'].mean(), 2) if not df['pressure'].isna().all() else 0.0
    avg_temperature = round(df['temperature'].mean(), 2) if not df['temperature'].isna().all() else 0.0
    
    # Compute equipment type distribution (convert numpy types for JSON)
    equipment_distribution = df['type'].value_counts().to_dict()
    equipment_distribution = _to_json_safe(equipment_distribution)
    
    # Prepare equipment data for charts (convert numpy types for JSON)
    equipment_data = df[['name', 'type', 'flowrate', 'pressure', 'temperature']].fillna(0).to_dict('records')
    equipment_data = _to_json_safe(equipment_data)
    
    return {
        'total_equipment': int(total_equipment),
        'avg_flowrate': float(avg_flowrate),
        'avg_pressure': float(avg_pressure),
        'avg_temperature': float(avg_temperature),
        'equipment_distribution': equipment_distribution,
        'equipment_data': equipment_data,
    }


def parse_csv_file(file_content: bytes) -> Tuple[bool, str, pd.DataFrame]:
    """
    Parse CSV file content into a DataFrame.
    
    Args:
        file_content: Raw bytes from uploaded file
        
    Returns:
        Tuple of (success, error_message, dataframe)
    """
    try:
        # Try different encodings
        for encoding in ['utf-8', 'latin-1', 'cp1252']:
            try:
                content = file_content.decode(encoding)
                break
            except UnicodeDecodeError:
                continue
        else:
            return False, "Could not decode file. Please use UTF-8 encoding.", pd.DataFrame()
        
        # Parse CSV
        df = pd.read_csv(io.StringIO(content))
        
        if df.empty:
            return False, "CSV file is empty.", pd.DataFrame()
        
        # Validate columns
        is_valid, error_msg = validate_csv_columns(df)
        if not is_valid:
            return False, error_msg, pd.DataFrame()
        
        return True, "", df
        
    except pd.errors.EmptyDataError:
        return False, "CSV file is empty.", pd.DataFrame()
    except pd.errors.ParserError as e:
        return False, f"CSV parsing error: {str(e)}", pd.DataFrame()
    except Exception as e:
        return False, f"Error processing file: {str(e)}", pd.DataFrame()
