#!/usr/bin/env python3
"""
Database initialization script
Creates all tables and optionally seeds initial data
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from database import init_db, SessionLocal
from models import User
from services import AuthService

def create_tables():
    """Create all database tables"""
    print("📊 Creating database tables...")
    init_db()
    print("✅ Tables created successfully")

def create_admin_user():
    """Create default admin user"""
    db = SessionLocal()
    try:
        existing_user = db.query(User).filter(User.username == "admin").first()
        if existing_user:
            print("⚠️  Admin user already exists")
            return
        
        AuthService.create_user(db, "admin", "admin123")
        print("✅ Admin user created (username: admin, password: admin123)")
        print("⚠️  Please change the password after first login!")
    except Exception as e:
        print(f"❌ Error creating admin user: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("🚀 IRI Scanner - Database Initialization")
    print("=" * 50)
    
    create_tables()
    
    response = input("\n📝 Create default admin user? (y/n): ")
    if response.lower() == 'y':
        create_admin_user()
    
    print("\n✅ Database initialization complete!")
