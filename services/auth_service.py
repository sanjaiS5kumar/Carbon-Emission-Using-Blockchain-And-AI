"""
Authentication Service for User, Auditor, and Admin Login
Handles user registration, login, and JWT token generation
"""

import json
import os
import hashlib
import jwt
from datetime import datetime, timedelta
from functools import wraps
from flask import request, jsonify


class AuthService:
    """
    Authentication service for managing user login and sessions
    """

    def __init__(self):
        self.users_file = 'data/users.json'
        self.secret_key = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
        self.admin_secret_key = os.getenv('ADMIN_SECRET_KEY', 'admin-master-key-2026')
        self._ensure_users_file()

    def _ensure_users_file(self):
        """Ensure users file exists"""
        if not os.path.exists(self.users_file):
            os.makedirs('data', exist_ok=True)
            with open(self.users_file, 'w') as f:
                json.dump([], f)

    def _load_users(self):
        """Load users from JSON file"""
        try:
            with open(self.users_file, 'r') as f:
                return json.load(f)
        except:
            return []

    def _save_users(self, users):
        """Save users to JSON file"""
        with open(self.users_file, 'w') as f:
            json.dump(users, f, indent=2)

    def _hash_password(self, password):
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()

    def _generate_token(self, user_id, email, role):
        """Generate JWT token"""
        payload = {
            'user_id': user_id,
            'email': email,
            'role': role,
            'exp': datetime.utcnow() + timedelta(days=7)
        }
        return jwt.encode(payload, self.secret_key, algorithm='HS256')

    def register_user(self, name, email, password, role='USER'):
        """
        Register a new user

        Args:
            name: User's full name
            email: User's email address
            password: User's password
            role: User role (USER, AUDITOR, ADMIN)

        Returns:
            dict: Success/error message
        """
        users = self._load_users()

        # Check if email already exists
        if any(u['email'] == email for u in users):
            return {'success': False, 'message': 'Email already registered'}

        # Create new user
        new_user = {
            'id': len(users) + 1,
            'name': name,
            'email': email,
            'password_hash': self._hash_password(password),
            'role': role.upper(),
            'created_at': datetime.now().isoformat(),
            'active': True
        }

        users.append(new_user)
        self._save_users(users)

        return {'success': True, 'message': 'User registered successfully', 'user_id': new_user['id']}

    def user_login(self, email, password):
        """
        User login (only USER role allowed)

        Args:
            email: User's email
            password: User's password

        Returns:
            dict: Login result with token
        """
        users = self._load_users()
        password_hash = self._hash_password(password)

        # Find user
        user = next((u for u in users if u['email'] == email and u['password_hash'] == password_hash), None)

        if not user:
            return {'success': False, 'message': 'Invalid email or password'}

        if user['role'] != 'USER':
            return {'success': False, 'message': 'Access denied. Please use the correct login page for your role.'}

        if not user.get('active', True):
            return {'success': False, 'message': 'Account is inactive'}

        # Generate token
        token = self._generate_token(user['id'], user['email'], user['role'])

        return {
            'success': True,
            'message': 'Login successful',
            'token': token,
            'user': {
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'role': user['role']
            },
            'redirect': '/dashboard/user'
        }

    def auditor_login(self, auditor_email, password):
        """
        Auditor login (only AUDITOR role allowed)

        Args:
            auditor_email: Auditor's email
            password: Auditor's password

        Returns:
            dict: Login result with token
        """
        users = self._load_users()
        password_hash = self._hash_password(password)

        # Find auditor
        user = next((u for u in users if u['email'] == auditor_email and u['password_hash'] == password_hash), None)

        if not user:
            return {'success': False, 'message': 'Invalid auditor email or password'}

        if user['role'] != 'AUDITOR':
            return {'success': False, 'message': 'Access denied. Please use the correct login page for your role.'}

        if not user.get('active', True):
            return {'success': False, 'message': 'Account is inactive'}

        # Generate token
        token = self._generate_token(user['id'], user['email'], user['role'])

        return {
            'success': True,
            'message': 'Auditor login successful',
            'token': token,
            'user': {
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'role': user['role']
            },
            'redirect': '/dashboard/auditor'
        }

    def admin_login(self, admin_email, password, admin_secret_key):
        """
        Admin login (only ADMIN role allowed + secret key validation)

        Args:
            admin_email: Admin's email
            password: Admin's password
            admin_secret_key: Admin master secret key

        Returns:
            dict: Login result with token
        """
        # Validate admin secret key first
        if admin_secret_key != self.admin_secret_key:
            return {'success': False, 'message': 'Invalid admin secret key'}

        users = self._load_users()
        password_hash = self._hash_password(password)

        # Find admin
        user = next((u for u in users if u['email'] == admin_email and u['password_hash'] == password_hash), None)

        if not user:
            return {'success': False, 'message': 'Invalid admin email or password'}

        if user['role'] != 'ADMIN':
            return {'success': False, 'message': 'Access denied. Please use the correct login page for your role.'}

        if not user.get('active', True):
            return {'success': False, 'message': 'Account is inactive'}

        # Generate token
        token = self._generate_token(user['id'], user['email'], user['role'])

        return {
            'success': True,
            'message': 'Admin login successful',
            'token': token,
            'user': {
                'id': user['id'],
                'name': user['name'],
                'email': user['email'],
                'role': user['role']
            },
            'redirect': '/dashboard/admin'
        }

    def verify_token(self, token):
        """
        Verify JWT token

        Args:
            token: JWT token string

        Returns:
            dict: Decoded token payload or None
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=['HS256'])
            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def get_user_by_id(self, user_id):
        """Get user by ID"""
        users = self._load_users()
        return next((u for u in users if u['id'] == user_id), None)


# Create global instance
auth_service = AuthService()


# Decorator for protected routes
def token_required(f):
    """Decorator to protect routes with JWT authentication"""
    @wraps(f)
    def decorated(*args, **kwargs):
        token = None

        # Check for token in headers
        if 'Authorization' in request.headers:
            auth_header = request.headers['Authorization']
            try:
                token = auth_header.split(' ')[1]  # Bearer <token>
            except:
                return jsonify({'success': False, 'message': 'Invalid token format'}), 401

        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401

        # Verify token
        payload = auth_service.verify_token(token)
        if not payload:
            return jsonify({'success': False, 'message': 'Token is invalid or expired'}), 401

        # Attach user info to request
        request.current_user = payload

        return f(*args, **kwargs)

    return decorated


def role_required(allowed_roles):
    """Decorator to check if user has required role"""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not hasattr(request, 'current_user'):
                return jsonify({'success': False, 'message': 'Authentication required'}), 401

            user_role = request.current_user.get('role')
            if user_role not in allowed_roles:
                return jsonify({'success': False, 'message': 'Insufficient permissions'}), 403

            return f(*args, **kwargs)

        return decorated
    return decorator
