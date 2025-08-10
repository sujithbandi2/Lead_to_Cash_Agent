"""
Data Models for Lead-to-Cash System
"""
from dataclasses import dataclass
from typing import List, Dict, Optional
from datetime import datetime
import uuid

@dataclass
class Lead:
    lead_id: str
    full_name: str
    email: str
    phone: str
    company_name: str
    role: str
    interest_category: str
    estimated_budget: float
    purchase_timeline: str
    created_at: datetime
    qualification_status: str = "pending"
    qualification_score: int = 0
    status: str = "new"

    @classmethod
    def create_new(cls, data: Dict) -> 'Lead':
        return cls(
            lead_id=str(uuid.uuid4())[:8],
            full_name=data['full_name'],
            email=data['email'],
            phone=data['phone'],
            company_name=data['company_name'],
            role=data['role'],
            interest_category=data['interest_category'],
            estimated_budget=data['estimated_budget'],
            purchase_timeline=data['purchase_timeline'],
            created_at=datetime.now()
        )

@dataclass
class Product:
    product_id: str
    category: str
    name: str
    description: str
    base_price: float
    unit: str
    specifications: str
    availability: bool = True
    lead_time_days: int = 30

@dataclass
class QuoteItem:
    product_id: str
    product_name: str
    quantity: int
    unit_price: float
    total_price: float

@dataclass
class Quote:
    quote_id: str
    lead_id: str
    items: List[QuoteItem]
    subtotal: float
    discount: float
    tax: float
    total: float
    valid_until: datetime
    status: str = "draft"
    created_at: datetime = None

    def __post_init__(self):
        if self.created_at is None:
            self.created_at = datetime.now()

@dataclass
class Order:
    order_id: str
    quote_id: str
    lead_id: str
    order_date: datetime
    expected_delivery: datetime
    status: str = "confirmed"
    total_amount: float = 0.0
    payment_status: str = "pending"

@dataclass
class Invoice:
    invoice_id: str
    order_id: str
    invoice_date: datetime
    due_date: datetime
    amount: float
    status: str = "pending"
    pdf_path: str = ""

@dataclass
class Payment:
    payment_id: str
    invoice_id: str
    payment_date: datetime
    amount: float
    method: str
    status: str = "completed"
    transaction_id: str = ""
