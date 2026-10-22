from functools import wraps
from flask_jwt_extended import get_jwt_identity
from flask import jsonify
from app.models.user import User


def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            user_id = get_jwt_identity()
            user = User.query.get(user_id)

            if not user:
                return jsonify({"error": "User not found"}), 404

            if user.role not in allowed_roles:
                return jsonify({"error": "Access denied. Insufficient permissions."}), 403

            return f(*args, **kwargs)

        return decorated_function

    return decorator


def expert_required(f):
    return role_required('expert')(f)


def client_required(f):
    return role_required('client')(f)


def client_only_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        user_id = get_jwt_identity()
        print(f"Checking access for user_id: {user_id}")

        user = User.query.get(user_id)
        print(f"User found: {user}, role: {user.role if user else 'None'}")

        if not user:
            return {"error": "User not found"}, 404

        if user.role != 'client':
            print(f"Access denied for role: {user.role}")
            return {"error": f"Access denied. Client access only. Your role: {user.role}"}, 403

        print(f"Access granted for client: {user_id}")
        return f(*args, **kwargs)

    return decorated_function


def admin_required(f):
    return role_required('admin')(f)


def expert_or_admin_required(f):
    return role_required('expert', 'admin')(f)


def client_or_admin_required(f):
    return role_required('client', 'admin')(f)