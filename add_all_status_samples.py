"""
Add ALL Sample Certificate Statuses to Railway Database
Creates test domains for: Expired, Critical, Warning, Valid, Self-signed, Hostname Mismatch
"""

from app import app, db
from models import Domain, Scan
from datetime import datetime, timedelta

def add_all_samples():
    """Add sample domains with various certificate statuses"""
    
    with app.app_context():
        print("\n" + "="*60)
        print("🎯 Adding ALL Sample Certificate Statuses")
        print("="*60 + "\n")
        
        samples = [
            {
                'hostname': 'expired-demo.example.com',
                'owner': 'Security Team - DEMO',
                'subject': 'CN=expired-demo.example.com, O=Demo Corp, C=US',
                'issuer': 'CN=Demo Certificate Authority, O=Demo Corp, C=US',
                'valid_from_days': -380,  # 380 days ago
                'valid_to_days': -15,     # Expired 15 days ago
                'expiry_status': 'Expired',
                'chain_status': 'Valid',
                'hostname_valid': True,
                'description': 'EXPIRED - Certificate expired 15 days ago'
            },
            {
                'hostname': 'critical-demo.example.com',
                'owner': 'IT Security - DEMO',
                'subject': 'CN=critical-demo.example.com, O=Demo Corp, C=US',
                'issuer': 'CN=Demo Certificate Authority, O=Demo Corp, C=US',
                'valid_from_days': -359,
                'valid_to_days': 5,       # Expires in 5 days (CRITICAL)
                'expiry_status': 'Critical',
                'chain_status': 'Valid',
                'hostname_valid': True,
                'description': 'CRITICAL - Expires in 5 days'
            },
            {
                'hostname': 'warning-demo.example.com',
                'owner': 'DevOps Team - DEMO',
                'subject': 'CN=warning-demo.example.com, O=Demo Corp, C=US',
                'issuer': 'CN=Demo Certificate Authority, O=Demo Corp, C=US',
                'valid_from_days': -340,
                'valid_to_days': 20,      # Expires in 20 days (WARNING)
                'expiry_status': 'Warning',
                'chain_status': 'Valid',
                'hostname_valid': True,
                'description': 'WARNING - Expires in 20 days'
            },
            {
                'hostname': 'valid-demo.example.com',
                'owner': 'Web Team - DEMO',
                'subject': 'CN=valid-demo.example.com, O=Demo Corp, C=US',
                'issuer': 'CN=Demo Certificate Authority, O=Demo Corp, C=US',
                'valid_from_days': -30,
                'valid_to_days': 335,     # Expires in 335 days (VALID)
                'expiry_status': 'Valid',
                'chain_status': 'Valid',
                'hostname_valid': True,
                'description': 'VALID - Expires in 335 days'
            },
            {
                'hostname': 'selfsigned-demo.example.com',
                'owner': 'Development Team - DEMO',
                'subject': 'CN=selfsigned-demo.example.com',
                'issuer': 'CN=selfsigned-demo.example.com',  # Self-signed!
                'valid_from_days': -10,
                'valid_to_days': 355,
                'expiry_status': 'Valid',
                'chain_status': 'Self-signed',  # Self-signed certificate
                'hostname_valid': True,
                'description': 'SELF-SIGNED - Untrusted certificate chain'
            },
            {
                'hostname': 'mismatch-demo.example.com',
                'owner': 'QA Team - DEMO',
                'subject': 'CN=wrong-hostname.example.com, O=Demo Corp, C=US',  # Different hostname!
                'issuer': 'CN=Demo Certificate Authority, O=Demo Corp, C=US',
                'valid_from_days': -50,
                'valid_to_days': 315,
                'expiry_status': 'Valid',
                'chain_status': 'Valid',
                'hostname_valid': False,  # Hostname mismatch!
                'description': 'HOSTNAME MISMATCH - Certificate CN does not match domain'
            }
        ]
        
        for idx, sample in enumerate(samples, 1):
            print(f"{idx}. Adding: {sample['hostname']}")
            
            # Check if exists
            existing = Domain.query.filter_by(hostname=sample['hostname']).first()
            if existing:
                Scan.query.filter_by(domain_id=existing.id).delete()
                db.session.delete(existing)
                db.session.commit()
                print(f"   ✅ Removed old sample")
            
            # Create domain
            domain = Domain(
                hostname=sample['hostname'],
                port=443,
                owner=sample['owner']
            )
            db.session.add(domain)
            db.session.flush()
            
            # Create scan
            scan = Scan(
                domain_id=domain.id,
                scan_time=datetime.utcnow(),
                subject=sample['subject'],
                issuer=sample['issuer'],
                valid_from=datetime.utcnow() + timedelta(days=sample['valid_from_days']),
                valid_to=datetime.utcnow() + timedelta(days=sample['valid_to_days']),
                fingerprint_sha256=sample['expiry_status'].upper() + '0' * 50,
                expiry_status=sample['expiry_status'],
                chain_status=sample['chain_status'],
                hostname_valid=sample['hostname_valid']
            )
            db.session.add(scan)
            db.session.commit()
            
            print(f"   ✅ {sample['description']}")
            print()
        
        print("="*60)
        print("✅ All Sample Statuses Added Successfully!")
        print("="*60)
        
        print("\n📊 Summary:")
        print("   1. expired-demo.example.com     → RED 'Expired' badge")
        print("   2. critical-demo.example.com    → RED 'Critical' badge")
        print("   3. warning-demo.example.com     → YELLOW 'Warning' badge")
        print("   4. valid-demo.example.com       → GREEN 'Valid' badge")
        print("   5. selfsigned-demo.example.com  → ORANGE 'Self-signed' badge")
        print("   6. mismatch-demo.example.com    → RED 'Hostname Mismatch' badge")
        
        print("\n🚀 Next Steps:")
        print("   1. Visit: https://sslguard-production.up.railway.app")
        print("   2. Login with admin credentials")
        print("   3. View Dashboard to see ALL certificate statuses")
        print("   4. Click on each domain to see detailed scan results")
        print("\n")

if __name__ == '__main__':
    add_all_samples()
