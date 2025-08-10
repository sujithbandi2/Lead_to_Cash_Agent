"""
Database Configuration and Schema
"""
import pandas as pd
import os

# Database file paths
DATABASE_PATH = os.path.join(os.path.dirname(__file__), '..', 'database')

DATABASE_FILES = {
    'leads': os.path.join(DATABASE_PATH, 'leads.xlsx'),
    'products': os.path.join(DATABASE_PATH, 'products.xlsx'),
    'quotes': os.path.join(DATABASE_PATH, 'quotes.xlsx'),
    'orders': os.path.join(DATABASE_PATH, 'orders.xlsx'),
    'invoices': os.path.join(DATABASE_PATH, 'invoices.xlsx'),
    'payments': os.path.join(DATABASE_PATH, 'payments.xlsx')
}

# Schema definitions
SCHEMAS = {
    'leads': {
        'lead_id': 'string',
        'full_name': 'string',
        'email': 'string',
        'phone': 'string',
        'company_name': 'string',
        'role': 'string',
        'interest_category': 'string',
        'estimated_budget': 'float',
        'purchase_timeline': 'string',
        'created_at': 'datetime',
        'qualification_status': 'string',
        'qualification_score': 'int',
        'status': 'string'
    },
    'products': {
        'product_id': 'string',
        'category': 'string',
        'name': 'string',
        'description': 'string',
        'base_price': 'float',
        'unit': 'string',
        'specifications': 'string',
        'availability': 'bool',
        'lead_time_days': 'int'
    },
    'quotes': {
        'quote_id': 'string',
        'lead_id': 'string',
        'products': 'string',  # JSON string
        'subtotal': 'float',
        'discount': 'float',
        'tax': 'float',
        'total': 'float',
        'valid_until': 'datetime',
        'status': 'string',
        'created_at': 'datetime'
    },
    'orders': {
        'order_id': 'string',
        'quote_id': 'string',
        'lead_id': 'string',
        'order_date': 'datetime',
        'expected_delivery': 'datetime',
        'status': 'string',
        'total_amount': 'float',
        'payment_status': 'string'
    },
    'invoices': {
        'invoice_id': 'string',
        'order_id': 'string',
        'invoice_date': 'datetime',
        'due_date': 'datetime',
        'amount': 'float',
        'status': 'string',
        'pdf_path': 'string'
    },
    'payments': {
        'payment_id': 'string',
        'invoice_id': 'string',
        'payment_date': 'datetime',
        'amount': 'float',
        'method': 'string',
        'status': 'string',
        'transaction_id': 'string'
    }
}

def initialize_database():
    """Initialize all database files with empty DataFrames"""
    for table_name, schema in SCHEMAS.items():
        file_path = DATABASE_FILES[table_name]
        if not os.path.exists(file_path):
            # Create empty DataFrame with correct schema
            df = pd.DataFrame(columns=list(schema.keys()))
            df.to_excel(file_path, index=False)
    return True
