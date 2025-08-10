"""
Email utility functions for the Lead-to-Cash system
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
from typing import Dict, List, Optional
from config.settings import APP_CONFIG
import os

def send_email(
    to_email: str,
    subject: str,
    body: str,
    attachments: Optional[List[str]] = None,
    email_type: str = "html"
) -> bool:
    """
    Send email with optional attachments

    Args:
        to_email: Recipient email address
        subject: Email subject
        body: Email body content
        attachments: List of file paths to attach
        email_type: "html" or "plain"

    Returns:
        bool: True if sent successfully, False otherwise
    """
    try:
        # Email configuration
        smtp_server = APP_CONFIG['email_settings']['smtp_server']
        smtp_port = APP_CONFIG['email_settings']['smtp_port']
        sender_email = APP_CONFIG['email_settings']['email']
        sender_password = APP_CONFIG['email_settings']['password']

        # Create message
        message = MIMEMultipart()
        message["From"] = sender_email
        message["To"] = to_email
        message["Subject"] = subject

        # Add body to email
        message.attach(MIMEText(body, email_type))

        # Add attachments if provided
        if attachments:
            for file_path in attachments:
                if os.path.exists(file_path):
                    with open(file_path, "rb") as attachment:
                        part = MIMEApplication(attachment.read(), Name=os.path.basename(file_path))
                        part['Content-Disposition'] = f'attachment; filename="{os.path.basename(file_path)}"'
                        message.attach(part)

        # Send email
        if sender_email and sender_password:
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(sender_email, sender_password)
            text = message.as_string()
            server.sendmail(sender_email, to_email, text)
            server.quit()
            return True
        else:
            # Demo mode - just log the email
            print(f"\n=== EMAIL SENT (DEMO MODE) ===")
            print(f"To: {to_email}")
            print(f"Subject: {subject}")
            print(f"Body:\n{body}")
            if attachments:
                print(f"Attachments: {', '.join(attachments)}")
            print("===============================\n")
            return True

    except Exception as e:
        print(f"Error sending email: {e}")
        return False

def format_quote_email(lead_data: Dict, quote_data: Dict) -> Dict:
    """
    Format quote notification email

    Args:
        lead_data: Lead information
        quote_data: Quote details

    Returns:
        Dict with subject and body
    """
    subject = f"Your Quote is Ready - {quote_data['quote_id']}"

    body = f"""
    Dear {lead_data['full_name']},

    Thank you for your interest in our electronics manufacturing services. 
    Your customized quote is now ready for review.

    Quote Details:
    - Quote ID: {quote_data['quote_id']}
    - Total Amount: ${quote_data['total']:,.2f}
    - Valid Until: {quote_data['valid_until'].strftime('%B %d, %Y')}

    You can review and accept your quote by visiting our portal or contacting us directly.

    Next Steps:
    1. Review your quote details
    2. Contact us with any questions
    3. Accept the quote to proceed with your order

    We appreciate your business and look forward to working with you.

    Best regards,
    Electronics Manufacturing Team

    Contact Information:
    Email: sales@electronicsmanufacturing.com
    Phone: (555) 123-4567
    """

    return {"subject": subject, "body": body}

def format_invoice_email(lead_data: Dict, invoice_data: Dict) -> Dict:
    """
    Format invoice notification email

    Args:
        lead_data: Lead information
        invoice_data: Invoice details

    Returns:
        Dict with subject and body
    """
    subject = f"Invoice {invoice_data['invoice_id']} - Payment Due"

    body = f"""
    Dear {lead_data['full_name']},

    Thank you for your order! Please find your invoice details below.

    Invoice Information:
    - Invoice ID: {invoice_data['invoice_id']}
    - Invoice Date: {invoice_data['invoice_date'].strftime('%B %d, %Y')}
    - Amount Due: ${invoice_data['amount']:,.2f}
    - Due Date: {invoice_data['due_date'].strftime('%B %d, %Y')}

    Payment Instructions:
    Please remit payment within 30 days of the invoice date.

    For questions about this invoice, please contact our accounting department.

    Thank you for your business!

    Best regards,
    Electronics Manufacturing Team

    Accounting Department:
    Email: accounting@electronicsmanufacturing.com
    Phone: (555) 123-4567
    """

    return {"subject": subject, "body": body}

def format_order_confirmation_email(lead_data: Dict, order_data: Dict) -> Dict:
    """
    Format order confirmation email

    Args:
        lead_data: Lead information
        order_data: Order details

    Returns:
        Dict with subject and body
    """
    subject = f"Order Confirmation - {order_data['order_id']}"

    body = f"""
    Dear {lead_data['full_name']},

    Your order has been confirmed and is now in production!

    Order Details:
    - Order ID: {order_data['order_id']}
    - Order Date: {order_data['order_date'].strftime('%B %d, %Y')}
    - Total Amount: ${order_data['total_amount']:,.2f}
    - Expected Delivery: {order_data['expected_delivery'].strftime('%B %d, %Y')}

    What happens next?
    1. Your order enters our production queue
    2. We'll send updates as your order progresses
    3. You'll receive tracking information once shipped

    Track your order status anytime through our customer portal.

    Thank you for choosing us for your electronics manufacturing needs!

    Best regards,
    Electronics Manufacturing Team

    Customer Service:
    Email: support@electronicsmanufacturing.com
    Phone: (555) 123-4567
    """

    return {"subject": subject, "body": body}
