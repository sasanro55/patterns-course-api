
from functools import wraps
from flask import request
from services.auth_service import AuthService


def token_required(function):
    @wraps(function)
    def wrapper(*args, **kwargs):
        token = request.headers.get("Authorization")
        auth_service = AuthService()

        if not token:
            return {
                "message": "Authorization token not found"
            }, 401

        if not auth_service.is_valid_token(token):
            return {
                "message": "Invalid authorization token"
            }, 401

        return function(*args, **kwargs)

    return wrapper
