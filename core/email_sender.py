"""
LocalFlow - Email Sender
Send license keys to customers via email
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import Tuple
import os


class EmailSender:
    """Send emails with license keys"""
    
    def __init__(
        self,
        smtp_server: str = "smtp.gmail.com",
        smtp_port: int = 587,
        sender_email: str = "",
        sender_password: str = ""
    ):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email or os.getenv("SENDER_EMAIL", "")
        self.sender_password = sender_password or os.getenv("SENDER_PASSWORD", "")
    
    def send_license_key(
        self,
        recipient_email: str,
        license_key: str,
        recipient_name: str = "Customer"
    ) -> Tuple[bool, str]:
        """Send license key via email"""
        
        if not self.sender_email or not self.sender_password:
            return False, "Email credentials not configured"
        
        try:
            # Create message
            msg = MIMEMultipart("alternative")
            msg["Subject"] = "Your LocalFlow PRO License Key"
            msg["From"] = self.sender_email
            msg["To"] = recipient_email
            
            # Email body
            text_body = f"""
Hello {recipient_name},

Thank you for purchasing LocalFlow PRO!

Your license key is:
{license_key}

To activate your PRO license:
1. Open LocalFlow application
2. Go to the "License" tab
3. Paste your license key in the activation field
4. Click "Activate"

Your PRO license includes:
✓ Unlimited batch renaming
✓ Unlimited CSV conversions
✓ No PDF watermarks
✓ Unlimited data entries
✓ Priority support

If you have any questions, please don't hesitate to contact us.

Best regards,
LocalFlow Team
"""
            
            html_body = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #2c3e50;">Thank You for Your Purchase! 🎉</h2>
        
        <p>Hello {recipient_name},</p>
        
        <p>Thank you for purchasing <strong>LocalFlow PRO</strong>!</p>
        
        <div style="background-color: #f8f9fa; border-left: 4px solid #28a745; padding: 15px; margin: 20px 0;">
            <p style="margin: 0; font-size: 14px; color: #666;">Your License Key:</p>
            <p style="margin: 10px 0 0 0; font-family: monospace; font-size: 16px; color: #000; word-break: break-all;">
                <strong>{license_key}</strong>
            </p>
        </div>
        
        <h3 style="color: #2c3e50;">Activation Instructions:</h3>
        <ol style="padding-left: 20px;">
            <li>Open LocalFlow application</li>
            <li>Go to the <strong>"License"</strong> tab</li>
            <li>Paste your license key in the activation field</li>
            <li>Click <strong>"Activate"</strong></li>
        </ol>
        
        <h3 style="color: #2c3e50;">Your PRO Features:</h3>
        <ul style="list-style: none; padding-left: 0;">
            <li>✓ Unlimited batch renaming</li>
            <li>✓ Unlimited CSV conversions</li>
            <li>✓ No PDF watermarks</li>
            <li>✓ Unlimited data entries</li>
            <li>✓ Priority support</li>
        </ul>
        
        <p style="margin-top: 30px;">If you have any questions, please don't hesitate to contact us.</p>
        
        <p style="color: #666; font-size: 14px; margin-top: 30px; border-top: 1px solid #ddd; padding-top: 20px;">
            Best regards,<br>
            <strong>LocalFlow Team</strong>
        </p>
    </div>
</body>
</html>
"""
            
            # Attach both plain text and HTML versions
            part1 = MIMEText(text_body, "plain")
            part2 = MIMEText(html_body, "html")
            msg.attach(part1)
            msg.attach(part2)
            
            # Send email
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            return True, f"License key sent to {recipient_email}"
        
        except Exception as e:
            return False, f"Failed to send email: {str(e)}"
    
    def send_payment_confirmation(
        self,
        recipient_email: str,
        transaction_id: str,
        amount: float,
        recipient_name: str = "Customer"
    ) -> Tuple[bool, str]:
        """Send payment confirmation email"""
        
        if not self.sender_email or not self.sender_password:
            return False, "Email credentials not configured"
        
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = "Payment Received - LocalFlow PRO"
            msg["From"] = self.sender_email
            msg["To"] = recipient_email
            
            text_body = f"""
Hello {recipient_name},

We have received your payment for LocalFlow PRO!

Transaction ID: {transaction_id}
Amount: ${amount:.2f}

Your license key will be sent to you shortly (usually within 24 hours).

Thank you for your purchase!

Best regards,
LocalFlow Team
"""
            
            html_body = f"""
<html>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
    <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
        <h2 style="color: #2c3e50;">Payment Received ✓</h2>
        
        <p>Hello {recipient_name},</p>
        
        <p>We have received your payment for <strong>LocalFlow PRO</strong>!</p>
        
        <div style="background-color: #f8f9fa; padding: 15px; margin: 20px 0; border-radius: 5px;">
            <p style="margin: 5px 0;"><strong>Transaction ID:</strong> {transaction_id}</p>
            <p style="margin: 5px 0;"><strong>Amount:</strong> ${amount:.2f}</p>
        </div>
        
        <p>Your license key will be sent to you shortly (usually within 24 hours).</p>
        
        <p>Thank you for your purchase!</p>
        
        <p style="color: #666; font-size: 14px; margin-top: 30px; border-top: 1px solid #ddd; padding-top: 20px;">
            Best regards,<br>
            <strong>LocalFlow Team</strong>
        </p>
    </div>
</body>
</html>
"""
            
            part1 = MIMEText(text_body, "plain")
            part2 = MIMEText(html_body, "html")
            msg.attach(part1)
            msg.attach(part2)
            
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.sender_email, self.sender_password)
                server.send_message(msg)
            
            return True, f"Confirmation sent to {recipient_email}"
        
        except Exception as e:
            return False, f"Failed to send email: {str(e)}"
