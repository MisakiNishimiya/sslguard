"""
Fix domains on Railway - Remove fake demo domains and add real ones.
Run this on Railway after deployment.
"""

from app import app
from models import db, Domain, Scan
from scanner import CertificateScanner, create_scan_record
from datetime import datetime
import sys

# Real domains to add
REAL_DOMAINS = [
    # Valid certificates
    {'hostname': 'google.com', 'port': 443, 'owner': 'Demo Team'},
    {'hostname': 'github.com', 'port': 443, 'owner': 'Demo Team'},
    {'hostname': 'microsoft.com', 'port': 443, 'owner': 'Demo Team'},
    {'hostname': 'amazon.com', 'port': 443, 'owner': 'Demo Team'},
    
    # Test certificates with issues (from badssl.com)
    {'hostname': 'expired.badssl.com', 'port': 443, 'owner': 'Security Team'},
    {'hostname': 'wrong.host.badssl.com', 'port': 443, 'owner': 'Security Team'},
    {'hostname': 'self-signed.badssl.com', 'port': 443, 'owner': 'Security Team'},
]

def fix_domains():
    """Remove fake domains and add real ones"""
    
    with app.app_context():
        print("=" * 60)
        print("🔧 Fixing SSLGuard Domains")
        print("=" * 60)
        
        # Step 1: Remove fake demo domains
        print("\n📋 Step 1: Removing fake demo domains...")
        fake_patterns = [
            '%-demo.example.com',
            'youtube.com/aygf'
        ]
        
        removed_count = 0
        for pattern in fake_patterns:
            fake_domains = Domain.query.filter(Domain.hostname.like(pattern)).all()
            for domain in fake_domains:
                print(f"  🗑️  Removing: {domain.hostname}:{domain.port}")
                db.session.delete(domain)
                removed_count += 1
        
        # Also remove youtube.com/aygf if it exists
        weird_domain = Domain.query.filter_by(hostname='youtube.com/aygf').first()
        if weird_domain:
            print(f"  🗑️  Removing: {weird_domain.hostname}")
            db.session.delete(weird_domain)
            removed_count += 1
        
        db.session.commit()
        print(f"  ✅ Removed {removed_count} fake domains")
        
        # Step 2: Add real domains
        print("\n📋 Step 2: Adding real domains...")
        added_count = 0
        
        for domain_data in REAL_DOMAINS:
            hostname = domain_data['hostname']
            port = domain_data['port']
            owner = domain_data['owner']
            
            existing = Domain.query.filter_by(hostname=hostname, port=port).first()
            
            if existing:
                print(f"  ⏭️  Already exists: {hostname}:{port}")
                continue
            
            domain = Domain(hostname=hostname, port=port, owner=owner)
            db.session.add(domain)
            db.session.commit()
            added_count += 1
            print(f"  ➕ Added: {hostname}:{port}")
        
        print(f"  ✅ Added {added_count} new domains")
        
        # Step 3: Scan all domains without scans
        print("\n📋 Step 3: Scanning domains...")
        all_domains = Domain.query.all()
        scanned_count = 0
        
        for domain in all_domains:
            # Check if domain has any scans
            has_scan = Scan.query.filter_by(domain_id=domain.id).first()
            
            if has_scan:
                print(f"  ⏭️  Already scanned: {domain.hostname}:{domain.port}")
                continue
            
            print(f"  🔍 Scanning: {domain.hostname}:{domain.port}")
            
            try:
                scanner = CertificateScanner(domain.hostname, domain.port, timeout=15)
                scan_data = scanner.scan()
                
                if scan_data:
                    scan = create_scan_record(domain.id, scan_data)
                    if scan:
                        db.session.add(scan)
                        db.session.commit()
                        print(f"     ✅ Success")
                        scanned_count += 1
                else:
                    scan = Scan(domain_id=domain.id, error=scanner.error or "Unknown error")
                    db.session.add(scan)
                    db.session.commit()
                    print(f"     ⚠️  Failed: {scanner.error}")
                    
            except Exception as e:
                print(f"     ❌ Error: {str(e)}")
                scan = Scan(domain_id=domain.id, error=str(e))
                db.session.add(scan)
                db.session.commit()
        
        print(f"  ✅ Scanned {scanned_count} domains successfully")
        
        # Summary
        print("\n" + "=" * 60)
        print("✅ Domain Fix Complete!")
        print("=" * 60)
        print(f"  Removed: {removed_count} fake domains")
        print(f"  Added: {added_count} real domains")
        print(f"  Scanned: {scanned_count} domains")
        
        total_domains = Domain.query.count()
        total_scans = Scan.query.count()
        print(f"\n📊 Current Database Status:")
        print(f"  Total Domains: {total_domains}")
        print(f"  Total Scans: {total_scans}")
        print("\n🎉 You can now refresh your dashboard to see real certificate data!")

if __name__ == '__main__':
    try:
        fix_domains()
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
