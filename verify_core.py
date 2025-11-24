import pandas as pd
import os
from app.utils.phone_validator import clean_phone_number
from app.utils.excel_processor import validate_excel, extract_placeholders, validate_columns, generate_preview

def test_phone_validation():
    print("\nTesting Phone Validation...")
    cases = [
        ("9876543210", "+919876543210", True),
        ("+14155552671", "+14155552671", True),
        ("invalid", "invalid", False),
        ("", "", False)
    ]
    
    for input_phone, expected, expected_valid in cases:
        formatted, is_valid, _ = clean_phone_number(input_phone, "91")
        print(f"Input: {input_phone} -> Output: {formatted}, Valid: {is_valid}")
        assert formatted == expected or (not is_valid and not expected_valid)

def test_excel_processing():
    print("\nTesting Excel Processing...")
    
    # Create dummy dataframe
    data = {
        'phone': ['9876543210', '9876543211'],
        'name': ['Alice', 'Bob'],
        'city': ['New York', 'London']
    }
    df = pd.DataFrame(data)
    
    # Test Validation
    validation = validate_excel(df)
    print(f"Validation Result: {validation}")
    assert validation['is_valid']
    
    # Test Placeholders
    msg = "Hello {name} from {city}!"
    placeholders = extract_placeholders(msg)
    print(f"Extracted Placeholders: {placeholders}")
    assert 'name' in placeholders and 'city' in placeholders
    
    # Test Column Validation
    col_val = validate_columns(df, placeholders)
    print(f"Column Validation: {col_val}")
    assert col_val['is_valid']
    
    # Test Preview
    preview = generate_preview(df, msg)
    print(f"Preview: {preview}")
    assert "Alice" in preview and "New York" in preview

if __name__ == "__main__":
    try:
        test_phone_validation()
        test_excel_processing()
        print("\n✅ All core utility tests passed!")
    except AssertionError as e:
        print(f"\n❌ Test failed: {e}")
    except Exception as e:
        print(f"\n❌ Error during testing: {e}")
