"""
Add Sample Expired Certificate to Railway Database
Creates a test domain with an expired certificate for demonstration
"""

from app import app, db
from models import Domain, Scan
from datetime import datetime, timedelta

def add_expired_sample():
    """Add a sample domain with expired certificate"""
    
    with app.app_context():
        print("\n" + "="*60)
        print("📍 Adding Sample EXPIRED Domain")
        print("="*60 + "\n")
        
        # Check if sample already exists
        existing = Domain.query.filter_by(hostname='expired-demo.example.com').first()
        if existing:
            print("⚠️  Sample expired domain already exists!")
            print(f"   Domain ID: {existing.id}")
            print(f"   Hostname: {existing.hostname}")
            
            # Delete it and recreate
            Scan.query.filter_by(domain_id=existing.id).delete()
            db.session.delete(existing)
            db.session.commit()
            print("   ✅ Old sample deleted\n")
        
        # Create expired domain
        expired_domain = Domain(
            hostname='expired-demo.example.com',
            port=443,
            owner='Security Team - DEMO'
        )
        db.session.add(expired_domain)
        db.session.flush()
        
        print(f"✅ Created domain: expired-demo.example.com")
        print(f"   Domain ID: {expired_domain.id}\n")
        
        # Create EXPIRED scan record (expired 15 days ago)
        expired_scan = Scan(
            domain_id=expired_domain.id,
            scan_time=datetime.utcnow(),
            subject='CN=expired-demo.example.com, O=Demo Corp, C=US',
            issuer='CN=Demo Certificate Authority, O=Demo Corp, C=US',
            valid_from=datetime.utcnow() - timedelta(days=380),  # Was valid 380 days ago
            valid_to=datetime.utcnow() - timedelta(days=15),     # EXPIRED 15 days ago
            fingerprint_sha256='EXPIRED' + '0' * 57,  # Fake fingerprint
            expiry_status='Expired',
            chain_status='Valid',
            hostname_valid=True
        )
        db.session.add(expired_scan)
        db.session.commit()
        
        print("✅ Created EXPIRED certificate scan:")
        print(f"   Subject: {expired_scan.subject}")
        print(f"   Issuer: {expired_scan.issuer}")
        print(f"   Valid From: {expired_scan.valid_from.strftime('%Y-%m-%d')}")
        print(f"   Valid To: {expired_scan.valid_to.strftime('%Y-%m-%d')}")
        print(f"   Status: {expired_scan.expiry_status}")
        print(f"   Days Since Expiry: 15 days ago")
        
        print("\n" + "="*60)
        print("✅ Sample Expired Domain Added Successfully!")
        print("="*60)
        
        print("\n🚀 Next Steps:")
        print("   1. Visit: https://sslguard-production.up.railway.app")
        print("   2. Login with admin credentials")
        print("   3. Check the Dashboard")
        print("   4. Look for 'expired-demo.example.com' with RED 'Expired' badge")
        print("\n")

if __name__ == '__main__':
    add_expired_sample()
