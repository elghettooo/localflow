"""
Demo: Complete payment processing workflow
This simulates a real Ko-fi payment notification
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.license import LicenseManager
from core.payment_tracker import PaymentTracker
from core.email_sender import EmailSender

def demo_payment_workflow():
    """Demonstrate complete payment workflow"""
    
    print("\n" + "="*70)
    print("LOCALFLOW PRO LICENSE - PAYMENT WORKFLOW DEMO")
    print("="*70)
    
    # Step 1: Customer gets their machine ID
    print("\n📱 STEP 1: Customer opens LocalFlow")
    print("-" * 70)
    license_mgr = LicenseManager()
    machine_id = license_mgr.get_machine_id()
    kofi_url = license_mgr.generate_kofi_url()
    
    print(f"✓ Machine ID: {machine_id[:32]}...")
    print(f"✓ Ko-fi URL: {kofi_url}")
    
    # Step 2: Simulate Ko-fi payment notification email
    print("\n💰 STEP 2: Customer donates on Ko-fi")
    print("-" * 70)
    
    # This is what you receive in your email from Ko-fi
    kofi_email = f"""
Subject: You received a donation from John Doe

Hi there!

John Doe just donated $10.00 to you on Ko-fi!

Message from John:
LocalFlow PRO License - Machine ID: {machine_id}

Supporter Details:
Name: John Doe
Email: johndoe@example.com
Amount: $10.00
Transaction ID: kofi_12345abc

Thank you for using Ko-fi!
"""
    
    print("✓ Ko-fi email received:")
    print(kofi_email[:200] + "...")
    
    # Step 3: Admin processes payment
    print("\n🛠️  STEP 3: Admin processes payment")
    print("-" * 70)
    
    tracker = PaymentTracker()
    
    # Add payment
    success, message = tracker.add_payment(
        machine_id=machine_id,
        transaction_id="kofi_12345abc",
        amount=10.0,
        payer_email="johndoe@example.com",
        payer_name="John Doe",
        payment_platform="kofi",
        notes="Demo payment"
    )
    print(f"✓ Payment recorded: {message}")
    
    # Generate license key
    license_key = license_mgr.generate_license_key()
    print(f"✓ License key generated: {license_key[:32]}...")
    
    # Verify payment
    success, message = tracker.verify_payment("kofi_12345abc", license_key)
    print(f"✓ Payment verified: {message}")
    
    # Step 4: Send email to customer
    print("\n📧 STEP 4: Send license key to customer")
    print("-" * 70)
    
    email_sender = EmailSender()
    
    print(f"Email configured: {email_sender.sender_email}")
    print(f"Recipient: johndoe@example.com")
    print(f"License key: {license_key[:32]}...")
    
    # Note: Actual email sending requires valid credentials
    print("\n⚠️  Email sending skipped in demo mode")
    print("   (Configure .env with real credentials to send emails)")
    
    # Step 5: Customer activates license
    print("\n✅ STEP 5: Customer activates PRO license")
    print("-" * 70)
    
    # Simulate customer entering the key
    activation_success = license_mgr.activate_pro(license_key)
    
    if activation_success:
        print("✓ License activated successfully!")
        print(f"✓ License type: {license_mgr.get_license_type()}")
        print(f"✓ Is PRO: {license_mgr.is_pro()}")
    
    # Show statistics
    print("\n📊 PAYMENT STATISTICS")
    print("-" * 70)
    stats = tracker.get_statistics()
    print(f"Total Payments: {stats['total_payments']}")
    print(f"Verified Payments: {stats['verified_payments']}")
    print(f"Pending Payments: {stats['pending_payments']}")
    print(f"Total Revenue: ${stats['total_revenue']:.2f}")
    
    print("\n" + "="*70)
    print("✅ DEMO COMPLETED SUCCESSFULLY!")
    print("="*70)
    
    print("\n📝 NEXT STEPS:")
    print("1. Configure real email credentials in .env")
    print("2. Run: python admin_tool.py")
    print("3. When you receive Ko-fi payment, paste email into admin tool")
    print("4. License key will be automatically sent to customer")
    
    # Cleanup demo data
    import os
    if os.path.exists("license.key"):
        os.remove("license.key")
    print("\n✓ Demo data cleaned up")

if __name__ == "__main__":
    demo_payment_workflow()
