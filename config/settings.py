"""
Application Configuration Settings
"""
import os
from dotenv import load_dotenv

load_dotenv()

APP_CONFIG = {
    'app_name': 'Lead-to-Cash Agent',
    'version': '1.0.0',
    'debug': True,
    'groq_api_key': os.getenv('GROQ_API_KEY', ''),
    'email_settings': {
        'smtp_server': 'smtp.gmail.com',
        'smtp_port': 587,
        'email': os.getenv('EMAIL', ''),
        'password': os.getenv('EMAIL_PASSWORD', '')
    }
}

# Lead qualification criteria
QUALIFICATION_CRITERIA = {
    'min_budget': 1000,  # Minimum budget in USD
    'valid_timelines': ['Immediate', '1-3 months', '3-6 months'],
    'target_industries': [
        'Manufacturing',
        'Electronics',
        'Automotive',
        'Aerospace',
        'Medical Devices',
        'Consumer Electronics',
        'Industrial Equipment'
    ],
    'company_size_ranges': [
        '1-10 employees',
        '11-50 employees', 
        '51-200 employees',
        '201-1000 employees',
        '1000+ employees'
    ]
}

# Product categories for electronics manufacturing
PRODUCT_CATEGORIES = {
    'PCB Assembly': {
        'description': 'Printed Circuit Board Assembly Services',
        'base_price': 50,
        'unit': 'per board'
    },
    'Electronic Components': {
        'description': 'Various Electronic Components and Parts',
        'base_price': 5,
        'unit': 'per component'
    },
    'Custom Electronics': {
        'description': 'Custom Electronic Device Manufacturing',
        'base_price': 500,
        'unit': 'per device'
    },
    'Testing Equipment': {
        'description': 'Electronic Testing and Measurement Equipment',
        'base_price': 1000,
        'unit': 'per unit'
    },
    'Sensors & IoT Devices': {
        'description': 'Smart Sensors and IoT Device Manufacturing',
        'base_price': 100,
        'unit': 'per device'
    }
}

# Pricing tiers and discounts
PRICING_CONFIG = {
    'volume_discounts': {
        100: 0.05,   # 5% discount for 100+ units
        500: 0.10,   # 10% discount for 500+ units
        1000: 0.15,  # 15% discount for 1000+ units
        5000: 0.20   # 20% discount for 5000+ units
    },
    'tax_rate': 0.08,  # 8% tax rate
    'payment_terms': {
        'immediate': {'discount': 0.02, 'days': 0},
        '30_days': {'discount': 0, 'days': 30},
        '60_days': {'discount': -0.01, 'days': 60}
    }
}
