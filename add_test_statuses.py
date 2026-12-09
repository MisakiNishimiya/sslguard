"""
Add test scan data to demonstrate Warning and Critical statuses
"""

from app import app
from models import db, Domain, Scan
from datetime import datetime, timedelta

def add_test_statuses():
    """Add domains with simulated warning and critical certificate statuses"""
    
    with app.app_context():
        print("🧪 Adding test status data...")
        
        # Test domain for WARNING status (20 days until expiry)
        warning_domain = Domain.query.filter_by(hostname='warning-test.badssl.com').first()
        if not warning_domain:
            warning_domain = Domain(
                hostname='warning-test.badssl.com',
                port=443,
                owner='Test Team'
            )
            db.session.add(warning_domain)
            db.session.commit()
        
        # Create a scan with certificate expiring in 20 days
        warning_scan = Scan(
            domain_id=warning_domain.id,
            scan_time=datetime.utcnow(),
            subject='CN=warning-test.badssl.com',
            issuer='CN=Test CA',
            valid_from=datetime.utcnow() - timedelta(days=70),
            valid_to=datetime.utcnow() + timedelta(days=20),  # 20 days from now
            expiry_status='Expiring Soon',
            chain_status='Valid',
            hostname_valid=True,
            fingerprint_sha256='test-fingerprint-warning'
        )
        db.session.add(warning_scan)
        
        # Test domain for CRITICAL status (5 days until expiry)
        critical_domain = Domain.query.filter_by(hostname='critical-test.badssl.com').first()
        if not critical_domain:
            critical_domain = Domain(
                hostname='critical-test.badssl.com',
                port=443,
                owner='Test Team'
            )
            db.session.add(critical_domain)
            db.session.commit()
        
        # Create a scan with certificate expiring in 5 days
        critical_scan = Scan(
            domain_id=critical_domain.id,
            scan_time=datetime.utcnow(),
            subject='CN=critical-test.badssl.com',
            issuer='CN=Test CA',
            valid_from=datetime.utcnow() - timedelta(days=85),
            valid_to=datetime.utcnow() + timedelta(days=5),  # 5 days from now
            expiry_status='Expiring Soon',
            chain_status='Valid',
            hostname_valid=True,
            fingerprint_sha256='test-fingerprint-critical'
        )
        db.session.add(critical_scan)
        
        db.session.commit()
        
        print("✅ Test data added successfully!")
        print(f"   - warning-test.badssl.com (expires in 20 days)")
        print(f"   - critical-test.badssl.com (expires in 5 days)")
        print("\nRefresh your dashboard to see Warning (yellow) and Critical (orange) statuses!")

if __name__ == '__main__':
    add_test_statuses()
