import pandas as pd
import re
from typing import List, Dict, Any
import io

def load_excel(file_content: bytes, filename: str) -> pd.DataFrame:
    """
    Load Excel or CSV file content into a DataFrame.
    """
    try:
        if filename.endswith('.csv'):
            df = pd.read_csv(io.BytesIO(file_content))
        elif filename.endswith(('.xls', '.xlsx')):
            df = pd.read_excel(io.BytesIO(file_content))
        else:
            raise ValueError("Unsupported file format. Please upload .csv or .xlsx")
            
        # Normalize column names: lowercase and strip spaces
        df.columns = df.columns.str.lower().str.strip()
        
        # Convert all data to string to avoid type issues during replacement
        df = df.astype(str)
        
        # Replace 'nan' strings with empty strings
        df = df.replace('nan', '')
        
        return df
    except Exception as e:
        raise ValueError(f"Error loading file: {str(e)}")

def validate_excel(df: pd.DataFrame) -> dict:
    """
    Validate if the DataFrame has the required structure.
    Returns a dict with 'is_valid' and 'error' message.
    """
    if df.empty:
        return {"is_valid": False, "error": "The uploaded file is empty."}
        
    if 'phone' not in df.columns:
        return {
            "is_valid": False, 
            "error": "Missing required column: 'phone'. Please ensure your file has a 'phone' column."
        }
        
    return {"is_valid": True, "error": None}

def extract_placeholders(message: str) -> List[str]:
    """
    Extract placeholder variables from message template.
    Matches {variable_name} pattern.
    """
    if not message:
        return []
    # Find all matches of {variable}
    return re.findall(r'\{([^}]+)\}', message)

def validate_columns(df: pd.DataFrame, placeholders: List[str]) -> dict:
    """
    Check if all extracted placeholders exist as columns in the DataFrame.
    """
    missing_cols = [p for p in placeholders if p.lower() not in df.columns]
    
    if missing_cols:
        return {
            "is_valid": False, 
            "error": f"Missing columns for placeholders: {', '.join(missing_cols)}"
        }
    
    return {"is_valid": True, "error": None}

def generate_preview(df: pd.DataFrame, message: str) -> str:
    """
    Generate a preview of the message using the first row of data.
    """
    if df.empty or not message:
        return ""
        
    try:
        first_row = df.iloc[0].to_dict()
        # Replace placeholders with values from the first row
        # We use a custom replacement to handle case insensitivity if needed, 
        # but we normalized columns to lowercase. 
        # So we should normalize placeholder keys too.
        
        preview_msg = message
        placeholders = extract_placeholders(message)
        
        for p in placeholders:
            val = first_row.get(p.lower(), f"{{MISSING: {p}}}")
            preview_msg = preview_msg.replace(f"{{{p}}}", str(val))
            
        return preview_msg
    except Exception as e:
        return f"Error generating preview: {str(e)}"
