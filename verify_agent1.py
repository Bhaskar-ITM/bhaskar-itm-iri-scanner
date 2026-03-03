"""
Verification script for Agent 1 deliverables
Tests that all components are working correctly
"""

from app import create_app
from app.extensions import db
from app.repositories import ProjectRepository, ProjectIPRepository, ReportRepository
from app.utils import validate_ip, validate_project_code

def verify_installation():
    print("=" * 60)
    print("Agent 1 - Core Framework Verification")
    print("=" * 60)
    
    # Test 1: Application Creation
    print("\n[1/6] Testing Flask application creation...")
    try:
        app = create_app()
        print("✓ Flask application created successfully")
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False
    
    # Test 2: Database Initialization
    print("\n[2/6] Testing database initialization...")
    try:
        with app.app_context():
            db.create_all()
            print("✓ Database tables created successfully")
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False
    
    # Test 3: Project Creation
    print("\n[3/6] Testing project creation...")
    try:
        with app.app_context():
            project = ProjectRepository.create(
                name='Verification Test',
                project_code='VERIFY-001',
                description='Testing Agent 1 deliverables',
                project_type='Internal'
            )
            print(f"✓ Project created: ID={project.id}, Code={project.project_code}")
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False
    
    # Test 4: Project with IPs
    print("\n[4/6] Testing project creation with IPs...")
    try:
        with app.app_context():
            ips = [
                {'ip': '192.168.1.1', 'desc': 'Test Server 1'},
                {'ip': '192.168.1.2', 'desc': 'Test Server 2'}
            ]
            project = ProjectRepository.create_with_ips(
                name='Multi-IP Test',
                project_code='VERIFY-002',
                description='Testing IP relationships',
                project_type='External',
                ips=ips
            )
            print(f"✓ Project with {len(project.ips_list)} IPs created successfully")
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False
    
    # Test 5: Report Creation
    print("\n[5/6] Testing report creation...")
    try:
        with app.app_context():
            report = ReportRepository.create(
                project_id=project.id,
                scan_key='ssl_enum',
                scan_name='SSL Cipher Enumeration',
                ip='192.168.1.1',
                ip_desc='Test Server 1',
                status='completed',
                scan_code='SCAN-001'
            )
            print(f"✓ Report created: ID={report.id}, Status={report.status}")
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False
    
    # Test 6: Validation Functions
    print("\n[6/6] Testing validation functions...")
    try:
        assert validate_ip('192.168.1.1') == True
        assert validate_ip('256.1.1.1') == False
        assert validate_project_code('TEST-001') == True
        assert validate_project_code('test@123') == False
        print("✓ All validation functions working correctly")
    except Exception as e:
        print(f"✗ Failed: {e}")
        return False
    
    # Summary
    print("\n" + "=" * 60)
    print("VERIFICATION COMPLETE")
    print("=" * 60)
    print("\n✓ All components verified successfully!")
    print("\nAgent 1 deliverables are ready for integration.")
    print("\nNext steps:")
    print("  • Agent 2: Integrate scan engine")
    print("  • Agent 3: Build report generation")
    print("  • Agent 4: Create UI and API routes")
    print("\n" + "=" * 60)
    
    return True

if __name__ == '__main__':
    success = verify_installation()
    exit(0 if success else 1)
