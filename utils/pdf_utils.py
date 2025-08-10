"""
PDF generation utilities for invoices and quotes
"""
from fpdf import FPDF
import os
from datetime import datetime
from typing import Dict, List

class InvoicePDF(FPDF):
    """Custom PDF class for invoices"""

    def header(self):
        """Add header to each page"""
        self.set_font('Arial', 'B', 16)
        self.cell(0, 10, 'Electronics Manufacturing Company', 0, 1, 'C')
        self.set_font('Arial', '', 10)
        self.cell(0, 5, '123 Manufacturing Street, Tech City, TC 12345', 0, 1, 'C')
        self.cell(0, 5, 'Phone: (555) 123-4567 | Email: sales@electronicsmanufacturing.com', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        """Add footer to each page"""
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Page {self.page_no()}', 0, 0, 'C')

def generate_invoice_pdf(invoice_id: str, invoice_data: Dict) -> str:
    """
    Generate PDF invoice

    Args:
        invoice_id: Unique invoice identifier
        invoice_data: Dictionary containing invoice details

    Returns:
        str: Path to generated PDF file
    """
    # Create PDF
    pdf = InvoicePDF()
    pdf.add_page()

    # Invoice title
    pdf.set_font('Arial', 'B', 20)
    pdf.cell(0, 10, 'INVOICE', 0, 1, 'C')
    pdf.ln(5)

    # Invoice details
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(100, 8, f'Invoice Number: {invoice_id}', 0, 0)
    pdf.cell(0, 8, f'Date: {invoice_data["invoice_date"].strftime("%B %d, %Y")}', 0, 1)
    pdf.cell(100, 8, f'Due Date: {invoice_data["due_date"].strftime("%B %d, %Y")}', 0, 1)
    pdf.ln(10)

    # Customer information
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 8, 'Bill To:', 0, 1)
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 6, invoice_data['customer']['company'], 0, 1)
    pdf.cell(0, 6, invoice_data['customer']['name'], 0, 1)
    pdf.cell(0, 6, invoice_data['customer']['email'], 0, 1)
    pdf.ln(10)

    # Items table header
    pdf.set_font('Arial', 'B', 10)
    pdf.set_fill_color(230, 230, 230)
    pdf.cell(80, 8, 'Description', 1, 0, 'L', True)
    pdf.cell(20, 8, 'Qty', 1, 0, 'C', True)
    pdf.cell(30, 8, 'Unit Price', 1, 0, 'C', True)
    pdf.cell(30, 8, 'Total', 1, 1, 'C', True)

    # Items
    pdf.set_font('Arial', '', 9)

    # If products is a JSON string, parse it
    items = invoice_data['items']
    if isinstance(items, str):
        import json
        items = json.loads(items)

    for item in items:
        pdf.cell(80, 6, str(item.get('name', 'Product'))[:35], 1, 0, 'L')
        pdf.cell(20, 6, str(item.get('quantity', 1)), 1, 0, 'C')
        pdf.cell(30, 6, f"${item.get('unit_price', 0):,.2f}", 1, 0, 'R')
        pdf.cell(30, 6, f"${item.get('line_total', 0):,.2f}", 1, 1, 'R')

    pdf.ln(5)

    # Totals
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(130, 8, 'Subtotal:', 0, 0, 'R')
    pdf.cell(30, 8, f"${invoice_data['subtotal']:,.2f}", 1, 1, 'R')

    pdf.cell(130, 8, 'Discount:', 0, 0, 'R')
    pdf.cell(30, 8, f"${invoice_data['discount']:,.2f}", 1, 1, 'R')

    pdf.cell(130, 8, 'Tax:', 0, 0, 'R')
    pdf.cell(30, 8, f"${invoice_data['tax']:,.2f}", 1, 1, 'R')

    pdf.set_font('Arial', 'B', 12)
    pdf.cell(130, 10, 'TOTAL:', 0, 0, 'R')
    pdf.cell(30, 10, f"${invoice_data['total']:,.2f}", 1, 1, 'R')

    pdf.ln(10)

    # Payment terms
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, 'Payment Terms: Net 30 days', 0, 1)
    pdf.cell(0, 6, 'Please remit payment to: accounting@electronicsmanufacturing.com', 0, 1)

    # Save PDF
    os.makedirs('invoices', exist_ok=True)
    filename = f'invoices/invoice_{invoice_id}.pdf'
    pdf.output(filename)

    return filename

def generate_quote_pdf(quote_id: str, quote_data: Dict, lead_data: Dict) -> str:
    """
    Generate PDF quote

    Args:
        quote_id: Unique quote identifier
        quote_data: Dictionary containing quote details
        lead_data: Dictionary containing lead information

    Returns:
        str: Path to generated PDF file
    """
    # Create PDF
    pdf = InvoicePDF()  # Reuse the same class
    pdf.add_page()

    # Quote title
    pdf.set_font('Arial', 'B', 20)
    pdf.cell(0, 10, 'QUOTATION', 0, 1, 'C')
    pdf.ln(5)

    # Quote details
    pdf.set_font('Arial', 'B', 12)
    pdf.cell(100, 8, f'Quote Number: {quote_id}', 0, 0)
    pdf.cell(0, 8, f'Date: {datetime.now().strftime("%B %d, %Y")}', 0, 1)
    pdf.cell(100, 8, f'Valid Until: {quote_data["valid_until"].strftime("%B %d, %Y")}', 0, 1)
    pdf.ln(10)

    # Customer information
    pdf.set_font('Arial', 'B', 14)
    pdf.cell(0, 8, 'Quote For:', 0, 1)
    pdf.set_font('Arial', '', 12)
    pdf.cell(0, 6, lead_data['company_name'], 0, 1)
    pdf.cell(0, 6, lead_data['full_name'], 0, 1)
    pdf.cell(0, 6, lead_data['email'], 0, 1)
    pdf.ln(10)

    # Items table (similar to invoice)
    pdf.set_font('Arial', 'B', 10)
    pdf.set_fill_color(230, 230, 230)
    pdf.cell(80, 8, 'Description', 1, 0, 'L', True)
    pdf.cell(20, 8, 'Qty', 1, 0, 'C', True)
    pdf.cell(30, 8, 'Unit Price', 1, 0, 'C', True)
    pdf.cell(30, 8, 'Total', 1, 1, 'C', True)

    # Items
    pdf.set_font('Arial', '', 9)

    items = quote_data['line_items']
    for item in items:
        pdf.cell(80, 6, str(item.get('name', 'Product'))[:35], 1, 0, 'L')
        pdf.cell(20, 6, str(item.get('quantity', 1)), 1, 0, 'C')
        pdf.cell(30, 6, f"${item.get('unit_price', 0):,.2f}", 1, 0, 'R')
        pdf.cell(30, 6, f"${item.get('line_total', 0):,.2f}", 1, 1, 'R')

    pdf.ln(5)

    # Totals
    pdf.set_font('Arial', 'B', 10)
    pdf.cell(130, 8, 'Subtotal:', 0, 0, 'R')
    pdf.cell(30, 8, f"${quote_data['subtotal']:,.2f}", 1, 1, 'R')

    if quote_data['discount_amount'] > 0:
        pdf.cell(130, 8, 'Discount:', 0, 0, 'R')
        pdf.cell(30, 8, f"${quote_data['discount_amount']:,.2f}", 1, 1, 'R')

    pdf.cell(130, 8, 'Tax:', 0, 0, 'R')
    pdf.cell(30, 8, f"${quote_data['tax_amount']:,.2f}", 1, 1, 'R')

    pdf.set_font('Arial', 'B', 12)
    pdf.cell(130, 10, 'TOTAL:', 0, 0, 'R')
    pdf.cell(30, 10, f"${quote_data['total_amount']:,.2f}", 1, 1, 'R')

    pdf.ln(10)

    # Quote terms
    pdf.set_font('Arial', '', 10)
    pdf.cell(0, 6, 'This quote is valid for 30 days from the date above.', 0, 1)
    pdf.cell(0, 6, 'Please contact us to accept this quote or discuss any modifications.', 0, 1)

    # Save PDF
    os.makedirs('quotes', exist_ok=True)
    filename = f'quotes/quote_{quote_id}.pdf'
    pdf.output(filename)

    return filename
