"""
decorators.py — Custom decorators for route protection.

A decorator is a function that "wraps" another function to add extra behaviour.
Here we create @role_required() which checks the JWT token's role claim
before allowing access to a protected route.

Usage example:
    @app.route('/admin/something')
    @role_required('admin')
    def admin_only_route():
        ...
"""

from functools import wraps
from flask import jsonify
from flask_jwt_extended import verify_jwt_in_request, get_jwt


def role_required(*roles):
    """
    Decorator factory — call with the allowed role(s).
    Example: @role_required('admin')
             @role_required('student', 'admin')
    """
    def decorator(fn):
        @wraps(fn)   # keeps the original function's name and docstring
        def wrapper(*args, **kwargs):
            # 1. Check that a valid JWT token exists in the request header
            verify_jwt_in_request()
            # 2. Read extra data (claims) from the token — we stored 'role' there at login
            claims = get_jwt()
            # 3. Check if the user's role is allowed
            if claims.get('role') not in roles:
                return jsonify({'error': 'Access denied: you do not have permission'}), 403
            # 4. All good — call the real route function
            return fn(*args, **kwargs)
        return wrapper
    return decorator
