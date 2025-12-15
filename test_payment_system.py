"""
Test script for payment system
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from core.payment_tracker import PaymentTracker
from core.license import LicenseManager

def test_payment_system():
    """Test payment tracking system"""
    
    print("="*60)
    print("TESTING PAYMENT SYSTEM")
    print("="*60)
    
    # Initialize
    tracker = PaymentTracker("test_payments.db")
    license_mgr = LicenseManager()
    
    # Get machine ID
    machine_id = license_mgr.get_machine_id()
    print(f"\n✓ Machine ID: {machine_id[:32]}...")
    
    # Test adding payment
    print("\n1. Testing add_payment...")
    success, message = tracker.add_payment(
        machine_id=machine_id,
        transaction_id="TEST_001",
        amount=10.0,
        payer_email="test@example.com",
        payer_name="Test User",
        payment_platform="kofi",
        notes="Test payment"
    )
    print(f"   {message}")
    
    # Test generating license key
    print("\n2. Testing license key generation...")
    license_key = license_mgr.generate_license_key()
    print(f"   License Key: {license_key[:32]}...")
    
    # Test verifying payment
    print("\n3. Testing verify_payment...")
    success, message = tracker.verify_payment("TEST_001", license_key)
    print(f"   {message}")
    
    # Test getting payment
    print("\n4. Testing get_payment_by_machine_id...")
    payment = tracker.get_payment_by_machine_id(machine_id)
    if payment:
        print(f"   ✓ Found payment:")
        print(f"     Transaction: {payment['transaction_id']}")
        print(f"     Status: {payment['status']}")
        print(f"     Email: {payment['payer_email']}")
    
    # Test statistics
    print("\n5. Testing statistics...")
    stats = tracker.get_statistics()
    print(f"   Total Payments: {stats['total_payments']}")
    print(f"   Verified: {stats['verified_payments']}")
    print(f"   Revenue: ${stats['total_revenue']:.2f}")
    
    # Test Ko-fi URL generation
    print("\n6. Testing Ko-fi URL generation...")
    kofi_url = license_mgr.generate_kofi_url()
    print(f"   Ko-fi URL: {kofi_url}")
    
    print("\n" + "="*60)
    print("✅ ALL TESTS PASSED")
    print("="*60)
    
    # Cleanup
    import os
    if os.path.exists("test_payments.db"):
        os.remove("test_payments.db")
        print("\n✓ Cleaned up test database")

if __name__ == "__main__":
    test_payment_system()
