"""
Seed database with REAL domains that have certificates in various states.
This script adds real domains so scanning will work in production.
"""

from app import app
from models import db, Domain
from scanner import CertificateScanner, create_scan_record
from models import Scan
from datetime import datetime

# Real domains with various certificate states
REAL_DOMAINS = [
    # Valid certificates (well-maintained sites)
    {'hostname': 'google.com', 'port': 443, 'owner': 'Demo Team', 'note': 'Valid cert'},
    {'hostname': 'github.com', 'port': 443, 'owner': 'Demo Team', 'note': 'Valid cert'},
    {'hostname': 'microsoft.com', 'port': 443, 'owner': 'Demo Team', 'note': 'Valid cert'},
    
    # Sites that might have expiring or interesting cert states
    {'hostname': 'badssl.com', 'port': 443, 'owner': 'Security Team', 'note': 'Testing site'},
    {'hostname': 'expired.badssl.com', 'port': 443, 'owner': 'Security Team', 'note': 'Expired cert test'},
    {'hostname': 'wrong.host.badssl.com', 'port': 443, 'owner': 'Security Team', 'note': 'Hostname mismatch test'},
    {'hostname': 'self-signed.badssl.com', 'port': 443, 'owner': 'Security Team', 'note': 'Self-signed cert test'},
    {'hostname': 'untrusted-root.badssl.com', 'port': 443, 'owner': 'Security Team', 'note': 'Untrusted root test'},
]

def seed_real_domains():
    """Add real domains and scan them"""
    
    with app.app_context():
        print("🌱 Seeding real domains...")
        
        # Clear existing demo domains
        demo_domains = Domain.query.filter(
            Domain.hostname.like('%-demo.example.com')
        ).all()
        
        for domain in demo_domains:
            print(f"  🗑️  Removing fake domain: {domain.hostname}")
            db.session.delete(domain)
        
        db.session.commit()
        print(f"  ✅ Removed {len(demo_domains)} fake domains")
        
        # Add real domains
        added_count = 0
        scanned_count = 0
        
        for domain_data in REAL_DOMAINS:
            hostname = domain_data['hostname']
            port = domain_data['port']
            owner = domain_data['owner']
            
            # Check if domain already exists
            existing = Domain.query.filter_by(hostname=hostname, port=port).first()
            
            if existing:
                print(f"  ⏭️  Domain already exists: {hostname}:{port}")
                continue
            
            # Add domain
            domain = Domain(hostname=hostname, port=port, owner=owner)
            db.session.add(domain)
            db.session.commit()
            added_count += 1
            
            print(f"  ➕ Added: {hostname}:{port}")
            
            # Scan the domain
            try:
                scanner = CertificateScanner(domain.hostname, domain.port)
                scan_data = scanner.scan()
                
                if scan_data:
                    scan = create_scan_record(domain.id, scan_data)
                    if scan:
                        db.session.add(scan)
                        db.session.commit()
                        print(f"     ✅ Scanned successfully")
                        scanned_count += 1
                    else:
                        print(f"     ⚠️  Scan completed but couldn't create record")
                else:
                    # Scan failed, save error
                    scan = Scan(domain_id=domain.id, error=scanner.error)
                    db.session.add(scan)
                    db.session.commit()
                    print(f"     ❌ Scan failed: {scanner.error}")
                    
            except Exception as e:
                print(f"     ❌ Scan error: {str(e)}")
                scan = Scan(domain_id=domain.id, error=str(e))
                db.session.add(scan)
                db.session.commit()
        
        print(f"\n✅ Seeding complete!")
        print(f"   Added: {added_count} new domains")
        print(f"   Scanned: {scanned_count} successfully")
        print(f"\n📝 Note: badssl.com domains are intentionally configured with various")
        print(f"   certificate issues for testing purposes.")

if __name__ == '__main__':
    seed_real_domains()
