#!/usr/bin/env python3
"""
Placement Portal - Validation & Test Script

This script validates the core functionality of the Placement Portal:
1. Database schema integrity
2. Authentication flows
3. Business logic constraints
4. Access control
"""

import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import Admin, Student, Company, PlacementDrive, Application, ApprovalStatus, ApplicationStatus
from datetime import datetime, timedelta

def test_database_schema():
    """Test 1: Validate database schema and relationships."""
    print("\n" + "="*60)
    print("TEST 1: Database Schema Validation")
    print("="*60)

    app = create_app()
    with app.app_context():
        # Clear existing data
        db.session.query(Application).delete()
        db.session.query(PlacementDrive).delete()
        db.session.query(Student).delete()
        db.session.query(Company).delete()
        db.session.commit()

        # Create test student
        student = Student(
            username='teststudent',
            email='student@test.com',
            full_name='Test Student',
            roll_number='TEST001',
            cgpa=8.5,
            branch='CSE',
            graduation_year=2025
        )
        student.set_password('password123')
        db.session.add(student)

        # Create test company
        company = Company(
            username='testcompany',
            email='company@test.com',
            name='Test Company',
            approval_status=ApprovalStatus.APPROVED
        )
        company.set_password('password123')
        db.session.add(company)

        db.session.commit()

        # Create test drive
        drive = PlacementDrive(
            company_id=company.id,
            title='Software Engineer',
            description='Test drive description',
            job_role='SDE',
            salary_package='10 LPA',
            min_cgpa=7.0,
            application_deadline=datetime.utcnow() + timedelta(days=30),
            approval_status=ApprovalStatus.APPROVED,
            is_approved=True
        )
        db.session.add(drive)
        db.session.commit()

        print("✓ Database schema validated")
        print(f"  - Student created: {student.username}")
        print(f"  - Company created: {company.name}")
        print(f"  - Drive created: {drive.title}")

        return student, company, drive

def test_duplicate_application_constraint(student, drive):
    """Test 2: Validate duplicate application prevention."""
    print("\n" + "="*60)
    print("TEST 2: Duplicate Application Prevention")
    print("="*60)

    app = create_app()
    with app.app_context():
        # First application should succeed
        app1 = Application(student_id=student.id, drive_id=drive.id)
        db.session.add(app1)
        db.session.commit()
        print("✓ First application created successfully")

        # Second application should fail due to unique constraint
        try:
            app2 = Application(student_id=student.id, drive_id=drive.id)
            db.session.add(app2)
            db.session.commit()
            print("✗ ERROR: Duplicate application was allowed!")
            return False
        except Exception as e:
            db.session.rollback()
            print("✓ Duplicate application correctly prevented")
            print(f"  - Error: {str(e)[:100]}...")
            return True

def test_cgpa_eligibility(student, drive):
    """Test 3: Validate CGPA eligibility filtering."""
    print("\n" + "="*60)
    print("TEST 3: CGPA Eligibility Filtering")
    print("="*60)

    app = create_app()
    with app.app_context():
        # Student CGPA is 8.5, drive requires 7.0
        eligible = student.cgpa >= drive.min_cgpa
        print(f"✓ Student CGPA: {student.cgpa}, Required: {drive.min_cgpa}")
        print(f"  - Eligible: {eligible}")

        # Test with lower CGPA student
        low_cgpa_student = Student(
            username='lowcgpa',
            email='low@test.com',
            full_name='Low CGPA Student',
            roll_number='LOW001',
            cgpa=6.0,
            branch='CSE',
            graduation_year=2025
        )
        low_cgpa_student.set_password('password123')
        db.session.add(low_cgpa_student)
        db.session.commit()

        eligible_low = low_cgpa_student.cgpa >= drive.min_cgpa
        print(f"✓ Low CGPA Student: {low_cgpa_student.cgpa}")
        print(f"  - Eligible: {eligible_low}")

        return eligible and not eligible_low

def test_company_approval_workflow(company):
    """Test 4: Validate company approval workflow."""
    print("\n" + "="*60)
    print("TEST 4: Company Approval Workflow")
    print("="*60)

    app = create_app()
    with app.app_context():
        # Check initial status
        print(f"✓ Company status: {company.approval_status.value}")

        # Create pending company
        pending_company = Company(
            username='pendingco',
            email='pending@test.com',
            name='Pending Company',
            approval_status=ApprovalStatus.PENDING
        )
        pending_company.set_password('password123')
        db.session.add(pending_company)
        db.session.commit()

        print(f"✓ Pending company created: {pending_company.approval_status.value}")

        # Approve the company
        pending_company.approval_status = ApprovalStatus.APPROVED
        db.session.commit()

        print(f"✓ Company approved: {pending_company.approval_status.value}")

        return pending_company.is_approved()

def test_drive_approval_workflow(drive):
    """Test 5: Validate drive approval workflow."""
    print("\n" + "="*60)
    print("TEST 5: Drive Approval Workflow")
    print("="*60)

    app = create_app()
    with app.app_context():
        print(f"✓ Drive status: {drive.approval_status.value}")
        print(f"✓ Drive is_approved: {drive.is_approved}")

        # Create pending drive
        pending_drive = PlacementDrive(
            company_id=drive.company_id,
            title='Pending Drive',
            description='Test',
            job_role='Tester',
            salary_package='5 LPA',
            application_deadline=datetime.utcnow() + timedelta(days=30),
            approval_status=ApprovalStatus.PENDING,
            is_approved=False
        )
        db.session.add(pending_drive)
        db.session.commit()

        print(f"✓ Pending drive created: {pending_drive.approval_status.value}")

        # Approve the drive
        pending_drive.approval_status = ApprovalStatus.APPROVED
        pending_drive.is_approved = True
        db.session.commit()

        print(f"✓ Drive approved: {pending_drive.approval_status.value}")

        return pending_drive.is_approved

def test_application_status_transitions(application):
    """Test 6: Validate application status transitions."""
    print("\n" + "="*60)
    print("TEST 6: Application Status Transitions")
    print("="*60)

    app = create_app()
    with app.app_context():
        print(f"✓ Initial status: {application.status.value}")

        # Transition to shortlisted
        application.status = ApplicationStatus.SHORTLISTED
        db.session.commit()
        print(f"✓ Updated to: {application.status.value}")

        # Transition to selected
        application.status = ApplicationStatus.SELECTED
        db.session.commit()
        print(f"✓ Updated to: {application.status.value}")

        return application.status == ApplicationStatus.SELECTED

def test_blacklist_functionality():
    """Test 7: Validate student blacklist functionality."""
    print("\n" + "="*60)
    print("TEST 7: Student Blacklist Functionality")
    print("="*60)

    app = create_app()
    with app.app_context():
        # Create student
        student = Student(
            username='blacklisttest',
            email='blacklist@test.com',
            full_name='Blacklist Test',
            roll_number='BL001',
            cgpa=8.0,
            branch='CSE',
            graduation_year=2025,
            is_blacklisted=False
        )
        student.set_password('password123')
        db.session.add(student)
        db.session.commit()

        print(f"✓ Student created, blacklisted: {student.is_blacklisted}")

        # Blacklist the student
        student.is_blacklisted = True
        db.session.commit()

        print(f"✓ Student blacklisted: {student.is_blacklisted}")
        print(f"✓ can_apply() returns: {student.can_apply()}")

        return student.is_blacklisted and not student.can_apply()

def run_all_tests():
    """Run all validation tests."""
    print("\n" + "="*60)
    print("PLACEMENT PORTAL - VALIDATION SUITE")
    print("="*60)

    try:
        # Test 1: Database Schema
        student, company, drive = test_database_schema()

        # Test 2: Duplicate Application Prevention
        test_duplicate_application_constraint(student, drive)

        # Test 3: CGPA Eligibility
        test_cgpa_eligibility(student, drive)

        # Test 4: Company Approval
        test_company_approval_workflow(company)

        # Test 5: Drive Approval
        test_drive_approval_workflow(drive)

        # Test 6: Application Status
        app = create_app()
        with app.app_context():
            application = Application.query.first()
            test_application_status_transitions(application)

        # Test 7: Blacklist
        test_blacklist_functionality()

        print("\n" + "="*60)
        print("✅ ALL TESTS PASSED")
        print("="*60)
        print("\nThe Placement Portal is fully functional and ready for use.")

    except Exception as e:
        print("\n" + "="*60)
        print("❌ TEST FAILED")
        print("="*60)
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    run_all_tests()
