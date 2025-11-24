import phonenumbers
from phonenumbers import NumberParseException

def clean_phone_number(phone: str, default_country_code: str = "91") -> tuple[str, bool, str]:
    """
    Clean and validate phone number.
    
    Args:
        phone: Raw phone number string
        default_country_code: Default country code to use if missing (without +)
        
    Returns:
        tuple: (formatted_number, is_valid, error_message)
    """
    if not phone:
        return "", False, "Phone number is empty"
        
    # Convert to string if it's not
    phone = str(phone).strip()
    
    # Remove common symbols
    clean_phone = "".join(c for c in phone if c.isdigit() or c == '+')
    
    try:
        # If number doesn't start with +, assume it needs country code
        if not clean_phone.startswith('+'):
            # If length is 10 (common in India/US), prepend default country code
            if len(clean_phone) == 10:
                clean_phone = f"+{default_country_code}{clean_phone}"
            else:
                # Try parsing as is, might fail if no country code
                pass
        
        # Parse the number
        # If it doesn't start with +, phonenumbers might need a region. 
        # But we want to enforce E.164 which usually implies country code is present or we added it.
        # Let's try parsing with a fallback region if provided country code matches a region, 
        # but simpler is to just ensure it has a +
        
        if not clean_phone.startswith('+'):
             clean_phone = f"+{default_country_code}{clean_phone}"

        parsed_number = phonenumbers.parse(clean_phone, None)
        
        if not phonenumbers.is_valid_number(parsed_number):
            return clean_phone, False, "Invalid phone number format"
            
        # Format to E.164
        formatted_number = phonenumbers.format_number(
            parsed_number, phonenumbers.PhoneNumberFormat.E164
        )
        
        return formatted_number, True, ""
        
    except NumberParseException:
        return clean_phone, False, "Could not parse phone number"
    except Exception as e:
        return clean_phone, False, f"Error validating number: {str(e)}"
