"""
Database Manager for Excel-based storage
"""
import pandas as pd
import os
import json
from datetime import datetime, timedelta
from typing import List, Dict, Optional
from config.database_config import DATABASE_FILES, SCHEMAS, initialize_database
from data.models import Lead, Product, Quote, Order, Invoice, Payment

class DatabaseManager:
    def __init__(self):
        # Initialize database files if they don't exist
        initialize_database()

    def _read_excel(self, table_name: str) -> pd.DataFrame:
        """Read data from Excel file"""
        try:
            return pd.read_excel(DATABASE_FILES[table_name])
        except Exception:
            return pd.DataFrame(columns=list(SCHEMAS[table_name].keys()))

    def _write_excel(self, table_name: str, df: pd.DataFrame):
        """Write data to Excel file"""
        df.to_excel(DATABASE_FILES[table_name], index=False)

    # Lead operations
    def create_lead(self, lead_data: Dict) -> str:
        """Create a new lead"""
        lead = Lead.create_new(lead_data)

        df = self._read_excel('leads')
        new_row = {
            'lead_id': lead.lead_id,
            'full_name': lead.full_name,
            'email': lead.email,
            'phone': lead.phone,
            'company_name': lead.company_name,
            'role': lead.role,
            'interest_category': lead.interest_category,
            'estimated_budget': lead.estimated_budget,
            'purchase_timeline': lead.purchase_timeline,
            'created_at': lead.created_at,
            'qualification_status': lead.qualification_status,
            'qualification_score': lead.qualification_score,
            'status': lead.status
        }

        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        self._write_excel('leads', df)

        return lead.lead_id

    def get_lead(self, lead_id: str) -> Optional[Dict]:
        """Get lead by ID"""
        df = self._read_excel('leads')
        lead_data = df[df['lead_id'] == lead_id]

        if lead_data.empty:
            return None

        return lead_data.iloc[0].to_dict()

    def update_lead_status(self, lead_id: str, status: str, qualification_status: str = None, score: int = None):
        """Update lead status and qualification"""
        df = self._read_excel('leads')
        mask = df['lead_id'] == lead_id

        if mask.any():
            df.loc[mask, 'status'] = status
            if qualification_status:
                df.loc[mask, 'qualification_status'] = qualification_status
            if score is not None:
                df.loc[mask, 'qualification_score'] = score

            self._write_excel('leads', df)

    def get_all_leads(self) -> List[Dict]:
        """Get all leads"""
        df = self._read_excel('leads')
        return df.to_dict('records')

    # Product operations
    def get_products_by_category(self, category: str) -> List[Dict]:
        """Get products by category"""
        df = self._read_excel('products')
        if df.empty:
            return []

        products = df[df['category'] == category]
        return products.to_dict('records')

    def get_all_products(self) -> List[Dict]:
        """Get all products"""
        df = self._read_excel('products')
        return df.to_dict('records')

    def initialize_products(self):
        """Initialize products with sample data"""
        from config.settings import PRODUCT_CATEGORIES

        products_data = []
        for category, info in PRODUCT_CATEGORIES.items():
            # Add sample products for each category
            for i in range(3):
                products_data.append({
                    'product_id': f"{category.lower().replace(' ', '_')}_{i+1}",
                    'category': category,
                    'name': f"{info['description']} - Model {i+1}",
                    'description': f"High-quality {info['description'].lower()}",
                    'base_price': info['base_price'] * (1 + i * 0.5),
                    'unit': info['unit'],
                    'specifications': f"Standard specifications for {category}",
                    'availability': True,
                    'lead_time_days': 30 + i * 10
                })

        df = pd.DataFrame(products_data)
        self._write_excel('products', df)

    # Quote operations
    def create_quote(self, quote_data: Dict) -> str:
        """Create a new quote"""
        df = self._read_excel('quotes')

        quote_id = f"Q{datetime.now().strftime('%Y%m%d')}{len(df)+1:03d}"

        new_row = {
            'quote_id': quote_id,
            'lead_id': quote_data['lead_id'],
            'products': json.dumps(quote_data['products']),
            'subtotal': quote_data['subtotal'],
            'discount': quote_data['discount'],
            'tax': quote_data['tax'],
            'total': quote_data['total'],
            'valid_until': quote_data['valid_until'],
            'status': 'active',
            'created_at': datetime.now()
        }

        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        self._write_excel('quotes', df)

        return quote_id

    def get_quote(self, quote_id: str) -> Optional[Dict]:
        """Get quote by ID"""
        df = self._read_excel('quotes')
        quote_data = df[df['quote_id'] == quote_id]

        if quote_data.empty:
            return None

        quote = quote_data.iloc[0].to_dict()
        quote['products'] = json.loads(quote['products'])
        return quote

    def get_quotes_by_lead(self, lead_id: str) -> List[Dict]:
        """Get all quotes for a lead"""
        df = self._read_excel('quotes')
        quotes = df[df['lead_id'] == lead_id]

        result = []
        for _, quote in quotes.iterrows():
            quote_dict = quote.to_dict()
            quote_dict['products'] = json.loads(quote_dict['products'])
            result.append(quote_dict)

        return result

    # Order operations
    def create_order(self, order_data: Dict) -> str:
        """Create a new order"""
        df = self._read_excel('orders')

        order_id = f"O{datetime.now().strftime('%Y%m%d')}{len(df)+1:03d}"

        new_row = {
            'order_id': order_id,
            'quote_id': order_data['quote_id'],
            'lead_id': order_data['lead_id'],
            'order_date': datetime.now(),
            'expected_delivery': datetime.now() + timedelta(days=30),
            'status': 'confirmed',
            'total_amount': order_data['total_amount'],
            'payment_status': 'pending'
        }

        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        self._write_excel('orders', df)

        return order_id

    def get_order(self, order_id: str) -> Optional[Dict]:
        """Get order by ID"""
        df = self._read_excel('orders')
        order_data = df[df['order_id'] == order_id]

        if order_data.empty:
            return None

        return order_data.iloc[0].to_dict()

    def update_order_status(self, order_id: str, status: str, payment_status: str = None):
        """Update order status"""
        df = self._read_excel('orders')
        mask = df['order_id'] == order_id

        if mask.any():
            df.loc[mask, 'status'] = status
            if payment_status:
                df.loc[mask, 'payment_status'] = payment_status

            self._write_excel('orders', df)

    def get_all_orders(self) -> List[Dict]:
        """Get all orders"""
        df = self._read_excel('orders')
        return df.to_dict('records')

    # Analytics methods
    def get_analytics_data(self) -> Dict:
        """Get analytics data for dashboard"""
        leads_df = self._read_excel('leads')
        quotes_df = self._read_excel('quotes')
        orders_df = self._read_excel('orders')

        return {
            'total_leads': len(leads_df),
            'qualified_leads': len(leads_df[leads_df['qualification_status'] == 'qualified']),
            'total_quotes': len(quotes_df),
            'total_orders': len(orders_df),
            'total_revenue': orders_df['total_amount'].sum() if not orders_df.empty else 0,
            'conversion_rate': (len(orders_df) / len(leads_df) * 100) if not leads_df.empty else 0
        }
