"""
company.py — Company API routes

Routes available to approved companies:
    GET  /api/company/dashboard                         → Stats + drives list
    GET  /api/company/profile                           → Get company profile
    PUT  /api/company/profile                           → Update company profile
    POST /api/company/drives                            → Create a new drive
    GET  /api/company/drives                            → List own drives
    GET  /api/company/drives/<id>                       → Get drive detail
    PATCH /api/company/drives/<id>/close                → Close a drive
    GET  /api/company/drives/<id>/applications          → View applicants
    PATCH /api/company/applications/<id>/status         → Update applicant status
"""

import json
from datetime import datetime
from flask import Blueprint, request, jsonify
from flask_jwt_extended import get_jwt_identity
from app.extensions import db, cache
from app.models import User, CompanyProfile, PlacementDrive, Application
from app.api.decorators import role_required

company_bp = Blueprint('company', __name__)


def _get_company():
    """
    Helper function: look up the company profile for whoever is logged in.
    Returns the CompanyProfile object, or an error response if not found.
    """
    user_id = int(get_jwt_identity())
    user = User.query.get(user_id)
    if not user or not user.company_profile:
        return None, jsonify({'error': 'Company profile not found'}), 404
    return user.company_profile, None, None


# ── Dashboard ──────────────────────────────────────────────────────────────────

@company_bp.route('/dashboard', methods=['GET'])
@role_required('company')
def dashboard():
    """Return company info, all drives, and application counts."""
    company, err, code = _get_company()
    if err:
        return err, code

    drives      = PlacementDrive.query.filter_by(company_id=company.id).all()
    drives_data = []
    for d in drives:
        dd = d.to_dict()
        dd['applicant_count'] = Application.query.filter_by(drive_id=d.id).count()
        drives_data.append(dd)

    return jsonify({
        'company': company.to_dict(),
        'drives': drives_data,
        'total_drives': len(drives),
        'total_applicants': sum(d['applicant_count'] for d in drives_data),
    }), 200


# ── Profile ────────────────────────────────────────────────────────────────────

@company_bp.route('/profile', methods=['GET'])
@role_required('company')
def get_profile():
    company, err, code = _get_company()
    if err:
        return err, code
    return jsonify(company.to_dict()), 200


@company_bp.route('/profile', methods=['PUT'])
@role_required('company')
def update_profile():
    company, err, code = _get_company()
    if err:
        return err, code

    data = request.get_json()
    # Only update fields that are provided (keep existing values otherwise)
    company.company_name = data.get('company_name', company.company_name)
    company.hr_contact   = data.get('hr_contact',   company.hr_contact)
    company.website      = data.get('website',      company.website)
    company.description  = data.get('description',  company.description)
    db.session.commit()
    cache.delete(f'company_{company.id}')
    return jsonify({'message': 'Profile updated', 'company': company.to_dict()}), 200


# ── Drives ─────────────────────────────────────────────────────────────────────

@company_bp.route('/drives', methods=['POST'])
@role_required('company')
def create_drive():
    """Create a new placement drive. It starts as 'pending' — admin must approve it."""
    company, err, code = _get_company()
    if err:
        return err, code

    # Only approved companies can post drives
    if company.approval_status != 'approved':
        return jsonify({'error': 'Your company must be approved by admin before creating drives'}), 403

    data = request.get_json()
    if not data:
        return jsonify({'error': 'No data provided'}), 400

    drive_name = data.get('drive_name', '').strip()
    job_title  = data.get('job_title', '').strip()
    if not drive_name or not job_title:
        return jsonify({'error': 'drive_name and job_title are required'}), 400

    # Build the eligibility criteria as a dict, then store as JSON string
    eligibility = {
        'min_cgpa': float(data.get('min_cgpa', 0.0)),
        'branches': data.get('branches', []),      # e.g. ["CS", "IT"]
        'grad_years': data.get('grad_years', [])   # e.g. [2025, 2026]
    }

    # Parse the deadline string into a Python datetime
    deadline = None
    deadline_str = data.get('application_deadline')
    if deadline_str:
        try:
            deadline = datetime.fromisoformat(deadline_str)
        except ValueError:
            return jsonify({'error': 'Invalid date format for application_deadline'}), 400

    drive = PlacementDrive(
        company_id=company.id,
        drive_name=drive_name,
        job_title=job_title,
        job_description=data.get('job_description', ''),
        eligibility_criteria=json.dumps(eligibility),
        application_deadline=deadline,
        salary=data.get('salary', ''),
        location=data.get('location', ''),
        interview_type=data.get('interview_type', 'In-person'),
        status='pending'   # must be approved by admin before students can see it
    )
    db.session.add(drive)
    db.session.commit()
    cache.delete('admin_stats')
    return jsonify({'message': 'Drive submitted for admin approval.', 'drive': drive.to_dict()}), 201


@company_bp.route('/drives', methods=['GET'])
@role_required('company')
def list_drives():
    """List all drives posted by this company."""
    company, err, code = _get_company()
    if err:
        return err, code
    drives = PlacementDrive.query.filter_by(company_id=company.id)\
                                 .order_by(PlacementDrive.created_at.desc()).all()
    return jsonify([d.to_dict() for d in drives]), 200


@company_bp.route('/drives/<int:drive_id>', methods=['GET'])
@role_required('company')
def get_drive(drive_id):
    company, err, code = _get_company()
    if err:
        return err, code
    # first_or_404 raises a 404 error if not found
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()
    return jsonify(drive.to_dict()), 200


@company_bp.route('/drives/<int:drive_id>/close', methods=['PATCH'])
@role_required('company')
def close_drive(drive_id):
    """Close a drive so no more applications are accepted."""
    company, err, code = _get_company()
    if err:
        return err, code
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()
    drive.status = 'closed'
    db.session.commit()
    cache.delete('approved_drives')
    return jsonify({'message': 'Drive closed', 'drive': drive.to_dict()}), 200


# ── Applications ───────────────────────────────────────────────────────────────

@company_bp.route('/drives/<int:drive_id>/applications', methods=['GET'])
@role_required('company')
def drive_applications(drive_id):
    """Get all student applications for a specific drive."""
    company, err, code = _get_company()
    if err:
        return err, code
    drive = PlacementDrive.query.filter_by(id=drive_id, company_id=company.id).first_or_404()
    apps  = Application.query.filter_by(drive_id=drive.id).all()
    return jsonify({
        'drive': drive.to_dict(),
        'applications': [a.to_dict() for a in apps]
    }), 200


@company_bp.route('/applications/<int:app_id>/status', methods=['PATCH'])
@role_required('company')
def update_application_status(app_id):
    """
    Update the status of a student's application.
    Status can be: shortlisted / selected / rejected / waiting / applied
    """
    company, err, code = _get_company()
    if err:
        return err, code

    application = Application.query.get_or_404(app_id)

    # Security check: make sure this application belongs to the logged-in company
    if application.drive.company_id != company.id:
        return jsonify({'error': 'Not authorized'}), 403

    data       = request.get_json()
    new_status = data.get('status')
    valid_statuses = ('shortlisted', 'selected', 'rejected', 'waiting', 'applied')

    if new_status not in valid_statuses:
        return jsonify({'error': f'Status must be one of: {", ".join(valid_statuses)}'}), 400

    application.status = new_status
    db.session.commit()
    return jsonify({'message': 'Status updated', 'application': application.to_dict()}), 200
