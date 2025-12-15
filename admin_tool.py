"""
LocalFlow - Admin Tool for License Key Management
CLI tool for processing payments and generating license keys
"""
import sys
import re
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from core.license import LicenseManager
from core.payment_tracker import PaymentTracker
from core.email_sender import EmailSender


class AdminTool:
    """Admin tool for managing payments and licenses"""
    
    def __init__(self):
        self.license_manager = LicenseManager()
        self.payment_tracker = PaymentTracker()
        self.email_sender = EmailSender()
    
    def extract_machine_id_from_text(self, text: str) -> str:
        """Extract machine ID from payment notification text"""
        # Look for patterns like "Machine ID: abc123..." or just a 64-char hex string
        
        # Pattern 1: "Machine ID: <hash>"
        match = re.search(r'Machine ID:\s*([a-f0-9]{32,64})', text, re.IGNORECASE)
        if match:
            return match.group(1)
        
        # Pattern 2: Standalone 64-char hex string
        match = re.search(r'\b([a-f0-9]{64})\b', text)
        if match:
            return match.group(1)
        
        # Pattern 3: Look for any long hex string
        match = re.search(r'([a-f0-9]{32,})', text)
        if match:
            return match.group(1)
        
        return ""
    
    def process_payment_email(self, email_text: str) -> tuple[bool, str]:
        """Process payment notification email and generate license key"""
        
        print("\n" + "="*60)
        print("PROCESSING PAYMENT")
        print("="*60)
        
        # Extract machine ID
        machine_id = self.extract_machine_id_from_text(email_text)
        
        if not machine_id:
            return False, "❌ Could not extract Machine ID from email"
        
        print(f"✓ Machine ID found: {machine_id[:32]}...")
        
        # Extract email address
        email_match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', email_text)
        payer_email = email_match.group(0) if email_match else ""
        
        if payer_email:
            print(f"✓ Customer email: {payer_email}")
        else:
            print("⚠ No email found in text")
            payer_email = input("Enter customer email address: ").strip()
        
        # Extract amount
        amount_match = re.search(r'\$?(\d+\.?\d*)', email_text)
        amount = float(amount_match.group(1)) if amount_match else 0.0
        
        if amount > 0:
            print(f"✓ Amount: ${amount:.2f}")
        
        # Extract name
        name_match = re.search(r'from\s+([A-Za-z\s]+)', email_text, re.IGNORECASE)
        payer_name = name_match.group(1).strip() if name_match else "Customer"
        
        print(f"✓ Customer name: {payer_name}")
        
        # Generate transaction ID
        transaction_id = f"MANUAL_{machine_id[:16]}_{int(datetime.now().timestamp())}"
        
        # Check if payment already exists for this machine
        existing = self.payment_tracker.get_payment_by_machine_id(machine_id)
        if existing:
            print(f"\n⚠ WARNING: Payment already exists for this machine!")
            print(f"  Transaction: {existing['transaction_id']}")
            print(f"  Status: {existing['status']}")
            
            confirm = input("\nContinue anyway? (y/n): ").strip().lower()
            if confirm != 'y':
                return False, "Cancelled by user"
        
        # Add payment record
        success, message = self.payment_tracker.add_payment(
            machine_id=machine_id,
            transaction_id=transaction_id,
            amount=amount,
            payer_email=payer_email,
            payer_name=payer_name,
            payment_platform="kofi",
            notes="Processed via admin tool"
        )
        
        if not success:
            return False, f"❌ {message}"
        
        print(f"✓ Payment record created: {transaction_id}")
        
        # Generate license key
        license_key = self.license_manager._generate_license_key(machine_id)
        print(f"✓ License key generated")
        
        # Verify payment and store key
        success, message = self.payment_tracker.verify_payment(
            transaction_id=transaction_id,
            license_key=license_key
        )
        
        if not success:
            return False, f"❌ {message}"
        
        print(f"✓ Payment verified")
        
        # Send email with license key
        print(f"\nSending license key to {payer_email}...")
        
        success, message = self.email_sender.send_license_key(
            recipient_email=payer_email,
            license_key=license_key,
            recipient_name=payer_name
        )
        
        if success:
            print(f"✓ {message}")
            print("\n" + "="*60)
            print("✅ PAYMENT PROCESSED SUCCESSFULLY")
            print("="*60)
            print(f"\nLicense Key: {license_key}")
            print(f"Sent to: {payer_email}")
            return True, "Payment processed and license key sent"
        else:
            print(f"⚠ Email failed: {message}")
            print("\n" + "="*60)
            print("⚠ PAYMENT PROCESSED BUT EMAIL FAILED")
            print("="*60)
            print(f"\nLicense Key: {license_key}")
            print(f"\nPlease manually send this key to: {payer_email}")
            return True, f"Payment processed but email failed. Key: {license_key}"
    
    def show_pending_payments(self):
        """Show all pending payments"""
        pending = self.payment_tracker.get_pending_payments()
        
        if not pending:
            print("\n✓ No pending payments")
            return
        
        print(f"\n{'='*80}")
        print(f"PENDING PAYMENTS ({len(pending)})")
        print(f"{'='*80}\n")
        
        for payment in pending:
            print(f"Transaction: {payment['transaction_id']}")
            print(f"Machine ID: {payment['machine_id'][:32]}...")
            print(f"Amount: ${payment['amount']:.2f}")
            print(f"Email: {payment['payer_email']}")
            print(f"Created: {payment['created_at']}")
            print("-" * 80)
    
    def show_statistics(self):
        """Show payment statistics"""
        stats = self.payment_tracker.get_statistics()
        
        print(f"\n{'='*60}")
        print("PAYMENT STATISTICS")
        print(f"{'='*60}")
        print(f"Total Payments: {stats['total_payments']}")
        print(f"Verified: {stats['verified_payments']}")
        print(f"Pending: {stats['pending_payments']}")
        print(f"Total Revenue: ${stats['total_revenue']:.2f}")
        print(f"{'='*60}\n")
    
    def interactive_mode(self):
        """Run interactive admin tool"""
        print("\n" + "="*60)
        print("LocalFlow Admin Tool - License Key Manager")
        print("="*60)
        
        while True:
            print("\nOptions:")
            print("1. Process payment email")
            print("2. Show pending payments")
            print("3. Show statistics")
            print("4. Generate key for machine ID")
            print("5. Exit")
            
            choice = input("\nSelect option (1-5): ").strip()
            
            if choice == "1":
                print("\nPaste the payment notification email (press Enter twice when done):")
                lines = []
                while True:
                    line = input()
                    if line == "" and lines and lines[-1] == "":
                        break
                    lines.append(line)
                
                email_text = "\n".join(lines)
                self.process_payment_email(email_text)
            
            elif choice == "2":
                self.show_pending_payments()
            
            elif choice == "3":
                self.show_statistics()
            
            elif choice == "4":
                machine_id = input("\nEnter machine ID: ").strip()
                if machine_id:
                    key = self.license_manager._generate_license_key(machine_id)
                    print(f"\nLicense Key: {key}")
            
            elif choice == "5":
                print("\nGoodbye!")
                break
            
            else:
                print("\n❌ Invalid option")


def main():
    """Main entry point"""
    from datetime import datetime
    
    admin = AdminTool()
    
    if len(sys.argv) > 1:
        # Process email from file
        email_file = sys.argv[1]
        with open(email_file, 'r') as f:
            email_text = f.read()
        admin.process_payment_email(email_text)
    else:
        # Interactive mode
        admin.interactive_mode()


if __name__ == "__main__":
    main()
