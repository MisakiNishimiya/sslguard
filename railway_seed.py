"""
SSLGuard - Railway Database Seeder
Seeds admin user + sample domains for Railway PostgreSQL deployment
"""

from app import app, db
from models import User, Domain, Scan
from scanner import CertificateScanner, create_scan_record
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta

def seed_railway_database():
    """Seed Railway PostgreSQL with admin user + sample domains"""
    
    with app.app_context():
        print("\n" + "="*60)
        print("🚀 Seeding Railway PostgreSQL Database")
        print("="*60 + "\n")
        
        # ============================================================
        # 1. CREATE ADMIN USER
        # ============================================================
        
        print("👤 Creating Admin User...")
        
        # Check if admin exists
        existing_admin = User.query.filter_by(username='admin').first()
        if existing_admin:
            print("   ⚠️  Admin user already exists")
            print(f"      Username: {existing_admin.username}")
            print(f"      Role: {existing_admin.role}")
        else:
            admin_user = User(
                username='admin',
                password_hash=generate_password_hash('admin123'),
                role='admin'
            )
            db.session.add(admin_user)
            db.session.commit()
            print("   ✅ Admin user created")
            print("      Username: admin")
            print("      Password: admin123")
            print("      ⚠️  Change password after first login!")
        
        # ============================================================
        # 2. CREATE VIEWER USER
        # ============================================================
        
        print("\n👤 Creating Viewer User...")
        
        existing_viewer = User.query.filter_by(username='viewer').first()
        if existing_viewer:
            print("   ⚠️  Viewer user already exists")
        else:
            viewer_user = User(
                username='viewer',
                password_hash=generate_password_hash('viewer123'),
                role='viewer'
            )
            db.session.add(viewer_user)
            db.session.commit()
            print("   ✅ Viewer user created")
            print("      Username: viewer")
            print("      Password: viewer123")
        
        # ============================================================
        # 3. ADD REAL SCANNABLE DOMAINS
        # ============================================================
        
        print("\n" + "="*60)
        print("📍 Adding Sample Domains (Real SSL Certificates)")
        print("="*60 + "\n")
        
        # Check if domains already exist
        existing_domains = Domain.query.count()
        if existing_domains > 0:
            print(f"   ⚠️  Database already has {existing_domains} domain(s)")
            print("   Skipping domain seeding to avoid duplicates")
        else:
            domains_to_add = [
                ('google.com', 443, 'DevOps Team'),
                ('github.com', 443, 'Security Team'),
                ('cloudflare.com', 443, 'IT Security'),
            ]
            
            for hostname, port, owner in domains_to_add:
                print(f"   Adding {hostname}...")
                domain = Domain(
                    hostname=hostname,
                    port=port,
                    owner=owner
                )
                db.session.add(domain)
                db.session.flush()
                
                # Perform initial scan
                try:
                    scanner = CertificateScanner(hostname, port)
                    cert_data = scanner.scan()
                    
                    if cert_data:
                        scan = create_scan_record(domain.id, cert_data)
                        db.session.add(scan)
                        print(f"      ✅ Scanned - Expires in {cert_data['days_until_expiry']} days")
                    else:
                        print(f"      ⚠️  Scan failed: {scanner.error}")
                except Exception as e:
                    print(f"      ⚠️  Scan error: {str(e)}")
            
            db.session.commit()
            print("\n   ✅ Sample domains added")
        
        # ============================================================
        # 4. SUMMARY
        # ============================================================
        
        print("\n" + "="*60)
        print("✅ Railway Database Seeded Successfully!")
        print("="*60)
        
        # Count records
        user_count = User.query.count()
        domain_count = Domain.query.count()
        scan_count = Scan.query.count()
        
        print(f"\n📊 Database Summary:")
        print(f"   Users:   {user_count}")
        print(f"   Domains: {domain_count}")
        print(f"   Scans:   {scan_count}")
        
        print("\n🔑 Login Credentials:")
        print("   Admin:")
        print("      Username: admin")
        print("      Password: admin123")
        print("\n   Viewer:")
        print("      Username: viewer")
        print("      Password: viewer123")
        
        print("\n🚀 Next Steps:")
        print("   1. Visit: https://sslguard-production.up.railway.app")
        print("   2. Login with admin credentials")
        print("   3. View your domains and SSL certificates")
        print("   4. Add more domains and test scanning")
        print("\n")

if __name__ == '__main__':
    seed_railway_database()
