"""
admin.py — Admin-only API routes

All routes here require a valid JWT token with role = 'admin'.
The @role_required('admin') decorator enforces this.

Routes:
    GET   /api/admin/dashboard                      → Stats overview
    GET   /api/admin/companies                      → List all companies
    PATCH /api/admin/companies/<id>/approve         → Approve or reject company
    PATCH /api/admin/companies/<id>/blacklist       → Blacklist/reinstate company
    GET   /api/admin/students                       → List all students
    PATCH /api/admin/students/<id>/blacklist        → Blacklist/reinstate student
    GET   /api/admin/drives                         → List all drives
    PATCH /api/admin/drives/<id>/approve            → Approve or reject a drive
    GET   /api/admin/applications                   → View all applications
"""

from flask import Blueprint, request, jsonify
from app.extensions import db, cache
from app.models import User, StudentProfile, CompanyProfile, PlacementDrive, Application
from app.api.decorators import role_required

admin_bp = Blueprint('admin', __name__)


# ── Dashboard ──────────────────────────────────────────────────────────────────

@admin_bp.route('/dashboard', methods=['GET'])
@role_required('admin')
def dashboard():
    """Return summary statistics for the admin overview page."""
    # Try to get cached stats first (avoids hitting the database every time)
    cached = cache.get('admin_stats')
    if cached:
        return jsonify(cached), 200

    # Count records from the database
    stats = {
        'total_students':    User.query.filter_by(role='student').count(),
        'total_companies':   User.query.filter_by(role='company').count(),
        'total_drives':      PlacementDrive.query.count(),
        'pending_companies': CompanyProfile.query.filter_by(approval_status='pending').count(),
        'pending_drives':    PlacementDrive.query.filter_by(status='pending').count(),
        'total_applications': Application.query.count(),
    }

    # Cache for 5 minutes so repeated refreshes don't spam the database
    cache.set('admin_stats', stats, timeout=300)
    return jsonify(stats), 200


# ── Companies ──────────────────────────────────────────────────────────────────

@admin_bp.route('/companies', methods=['GET'])
@role_required('admin')
def list_companies():
    """List all companies. Use ?search=name to filter."""
    search = request.args.get('search', '').strip()
    query  = CompanyProfile.query.join(User)

    if search:
        # ilike = case-insensitive LIKE search
        query = query.filter(
            db.or_(
                CompanyProfile.company_name.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
            )
        )
    return jsonify([c.to_dict() for c in query.all()]), 200


@admin_bp.route('/companies/<int:company_id>/approve', methods=['PATCH'])
@role_required('admin')
def approve_company(company_id):
    """Approve or reject a company registration."""
    data   = request.get_json()
    action = data.get('action')   # 'approved' or 'rejected'

    if action not in ('approved', 'rejected'):
        return jsonify({'error': 'action must be "approved" or "rejected"'}), 400

    company = CompanyProfile.query.get_or_404(company_id)
    company.approval_status = action
    db.session.commit()
    cache.delete('admin_stats')   # refresh the stats cache
    return jsonify({'message': f'Company {action}', 'company': company.to_dict()}), 200


@admin_bp.route('/companies/<int:company_id>/blacklist', methods=['PATCH'])
@role_required('admin')
def blacklist_company(company_id):
    """Blacklist (or reinstate) a company. Blacklisting also closes their drives."""
    data      = request.get_json()
    blacklist = data.get('blacklist', True)   # True = blacklist, False = reinstate

    company = CompanyProfile.query.get_or_404(company_id)
    company.user.is_blacklisted = blacklist
    company.user.is_active      = not blacklist

    # Close all this company's open drives when blacklisting
    if blacklist:
        for drive in company.drives:
            if drive.status in ('pending', 'approved'):
                drive.status = 'closed'

    db.session.commit()
    cache.delete('admin_stats')
    status = 'blacklisted' if blacklist else 'reinstated'
    return jsonify({'message': f'Company {status}'}), 200


# ── Students ───────────────────────────────────────────────────────────────────

@admin_bp.route('/students', methods=['GET'])
@role_required('admin')
def list_students():
    """List all students. Use ?search=name to filter."""
    search = request.args.get('search', '').strip()
    query  = StudentProfile.query.join(User)

    if search:
        query = query.filter(
            db.or_(
                StudentProfile.full_name.ilike(f'%{search}%'),
                StudentProfile.department.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
            )
        )
    return jsonify([s.to_dict() for s in query.all()]), 200


@admin_bp.route('/students/<int:student_id>/blacklist', methods=['PATCH'])
@role_required('admin')
def blacklist_student(student_id):
    """Blacklist or reinstate a student."""
    data      = request.get_json()
    blacklist = data.get('blacklist', True)

    student = StudentProfile.query.get_or_404(student_id)
    student.user.is_blacklisted = blacklist
    student.user.is_active      = not blacklist
    db.session.commit()
    cache.delete('admin_stats')
    status = 'blacklisted' if blacklist else 'reinstated'
    return jsonify({'message': f'Student {status}'}), 200


# ── Drives ─────────────────────────────────────────────────────────────────────

@admin_bp.route('/drives', methods=['GET'])
@role_required('admin')
def list_drives():
    """List all drives. Filter by ?status=pending and/or ?search=name."""
    status = request.args.get('status', '')
    search = request.args.get('search', '').strip()
    query  = PlacementDrive.query

    if status:
        query = query.filter_by(status=status)
    if search:
        query = query.filter(PlacementDrive.drive_name.ilike(f'%{search}%'))

    drives = query.order_by(PlacementDrive.created_at.desc()).all()
    return jsonify([d.to_dict() for d in drives]), 200


@admin_bp.route('/drives/<int:drive_id>/approve', methods=['PATCH'])
@role_required('admin')
def approve_drive(drive_id):
    """Approve or reject a placement drive."""
    data   = request.get_json()
    action = data.get('action')

    if action not in ('approved', 'rejected'):
        return jsonify({'error': 'action must be "approved" or "rejected"'}), 400

    drive = PlacementDrive.query.get_or_404(drive_id)

    # Can only approve drives from already-approved companies
    if action == 'approved' and drive.company.approval_status != 'approved':
        return jsonify({'error': 'Company is not approved yet'}), 400

    drive.status = action
    db.session.commit()
    cache.delete('admin_stats')
    cache.delete('approved_drives')
    return jsonify({'message': f'Drive {action}', 'drive': drive.to_dict()}), 200


# ── Applications ───────────────────────────────────────────────────────────────

@admin_bp.route('/applications', methods=['GET'])
@role_required('admin')
def list_applications():
    """View all student applications across all drives."""
    apps = Application.query.order_by(Application.applied_at.desc()).all()
    return jsonify([a.to_dict() for a in apps]), 200
