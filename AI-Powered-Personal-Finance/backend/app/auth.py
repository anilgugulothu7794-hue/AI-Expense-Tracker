from functools import wraps
from flask import request, jsonify, current_app
import jwt
from .models import User

def create_token(user):
    return jwt.encode({"user_id": user.id}, current_app.config["SECRET_KEY"], algorithm="HS256")

def token_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return jsonify({"error": "Authorization token required"}), 401
        try:
            token = header.split(" ", 1)[1]
            data = jwt.decode(token, current_app.config["SECRET_KEY"], algorithms=["HS256"])
            user = User.query.get(data["user_id"])
            if not user:
                raise ValueError("User not found")
        except Exception:
            return jsonify({"error": "Invalid or expired token"}), 401
        return fn(user, *args, **kwargs)
    return wrapper
