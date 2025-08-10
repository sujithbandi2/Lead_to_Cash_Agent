"""
Validation utilities for the Lead-to-Cash system
"""
import re
from typing import Dict, List, Tuple
from datetime import datetime

def validate_email(email: str) -> bool:
    """
    Validate email format

    Args:
        email: Email address to validate

    Returns:
        bool: True if valid, False otherwise
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))

def validate_phone(phone: str) -> bool:
    """
    Validate phone number format

    Args:
        phone: Phone number to validate

    Returns:
        bool: True if valid, False otherwise
    """
    # Remove all non-digit characters
    digits_only = re.sub(r'\D', '', phone)

    # Check if it has 10 digits (US format)
    return len(digits_only) == 10

def validate_lead_form(form_data: Dict) -> Tuple[bool, List[str]]:
    """
    Validate lead capture form data

    Args:
        form_data: Dictionary containing form fields

    Returns:
        Tuple[bool, List[str]]: (is_valid, list_of_errors)
    """
    errors = []

    # Required fields
    required_fields = [
        'full_name', 'email', 'phone', 'company_name', 
        'role', 'interest_category', 'estimated_budget', 'purchase_timeline'
    ]

    for field in required_fields:
        if not form_data.get(field) or str(form_data.get(field)).strip() == '':
            errors.append(f'{field.replace("_", " ").title()} is required')

    # Email validation
    if form_data.get('email') and not validate_email(form_data['email']):
        errors.append('Please enter a valid email address')

    # Phone validation
    if form_data.get('phone') and not validate_phone(form_data['phone']):
        errors.append('Please enter a valid phone number (10 digits)')

    # Budget validation
    try:
        budget = float(form_data.get('estimated_budget', 0))
        if budget <= 0:
            errors.append('Budget must be greater than 0')
    except (ValueError, TypeError):
        errors.append('Budget must be a valid number')

    # Name validation (no numbers)
    if form_data.get('full_name') and any(char.isdigit() for char in form_data['full_name']):
        errors.append('Full name should not contain numbers')

    return len(errors) == 0, errors

def validate_product_selection(selected_products: List[Dict]) -> Tuple[bool, List[str]]:
    """
    Validate product selection data

    Args:
        selected_products: List of selected products with quantities

    Returns:
        Tuple[bool, List[str]]: (is_valid, list_of_errors)
    """
    errors = []

    if not selected_products:
        errors.append('Please select at least one product')
        return False, errors

    for i, product in enumerate(selected_products):
        # Check required fields
        if not product.get('product_id'):
            errors.append(f'Product {i+1}: Product ID is missing')

        # Check quantity
        try:
            quantity = int(product.get('quantity', 0))
            if quantity <= 0:
                errors.append(f'Product {i+1}: Quantity must be greater than 0')
        except (ValueError, TypeError):
            errors.append(f'Product {i+1}: Quantity must be a valid number')

        # Check price
        try:
            price = float(product.get('base_price', 0))
            if price <= 0:
                errors.append(f'Product {i+1}: Price must be greater than 0')
        except (ValueError, TypeError):
            errors.append(f'Product {i+1}: Price must be a valid number')

    return len(errors) == 0, errors

def sanitize_input(input_str: str) -> str:
    """
    Sanitize user input to prevent XSS and injection attacks

    Args:
        input_str: String to sanitize

    Returns:
        str: Sanitized string
    """
    if not isinstance(input_str, str):
        return str(input_str)

    # Remove HTML tags
    clean = re.sub('<.*?>', '', input_str)

    # Remove potentially dangerous characters
    clean = re.sub(r'[<>"\'\\]', '', clean)

    # Limit length
    clean = clean[:500]  # Max 500 characters

    return clean.strip()

def validate_quote_data(quote_data: Dict) -> Tuple[bool, List[str]]:
    """
    Validate quote data before generation

    Args:
        quote_data: Quote data dictionary

    Returns:
        Tuple[bool, List[str]]: (is_valid, list_of_errors)
    """
    errors = []

    # Check required fields
    required_fields = ['lead_id', 'line_items', 'subtotal', 'total_amount']

    for field in required_fields:
        if field not in quote_data:
            errors.append(f'Missing required field: {field}')

    # Validate amounts
    try:
        subtotal = float(quote_data.get('subtotal', 0))
        total = float(quote_data.get('total_amount', 0))

        if subtotal <= 0:
            errors.append('Subtotal must be greater than 0')

        if total <= 0:
            errors.append('Total amount must be greater than 0')

    except (ValueError, TypeError):
        errors.append('Invalid numeric values in quote data')

    # Validate line items
    line_items = quote_data.get('line_items', [])
    if not line_items:
        errors.append('Quote must have at least one line item')

    for i, item in enumerate(line_items):
        if not item.get('product_id'):
            errors.append(f'Line item {i+1}: Missing product ID')

        try:
            quantity = int(item.get('quantity', 0))
            if quantity <= 0:
                errors.append(f'Line item {i+1}: Quantity must be greater than 0')
        except (ValueError, TypeError):
            errors.append(f'Line item {i+1}: Invalid quantity')

    return len(errors) == 0, errors

def format_phone_number(phone: str) -> str:
    """
    Format phone number to standard format

    Args:
        phone: Raw phone number

    Returns:
        str: Formatted phone number
    """
    # Remove all non-digit characters
    digits = re.sub(r'\D', '', phone)

    # Format as (XXX) XXX-XXXX
    if len(digits) == 10:
        return f'({digits[:3]}) {digits[3:6]}-{digits[6:]}'
    else:
        return phone  # Return original if not 10 digits

def format_currency(amount: float) -> str:
    """
    Format currency amount

    Args:
        amount: Numeric amount

    Returns:
        str: Formatted currency string
    """
    return f'${amount:,.2f}'

def calculate_business_days(start_date: datetime, days: int) -> datetime:
    """
    Calculate business days from start date

    Args:
        start_date: Starting date
        days: Number of business days to add

    Returns:
        datetime: End date
    """
    current_date = start_date
    added_days = 0

    while added_days < days:
        current_date = current_date.replace(day=current_date.day + 1)
        # Skip weekends (Saturday = 5, Sunday = 6)
        if current_date.weekday() < 5:
            added_days += 1

    return current_date
