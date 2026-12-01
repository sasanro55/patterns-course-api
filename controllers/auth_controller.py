
from flask import request
from flask_restful import Resource
from services.auth_service import AuthService


class AuthController(Resource):
    def __init__(self):
        self.auth_service = AuthService()

    def post(self):
        data = request.get_json(silent=True) or {}

        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return {
                "message": "Username and password are required"
            }, 400

        token = self.auth_service.authenticate(username, password)

        if token is None:
            return {
                "message": "Unauthorized"
            }, 401

        return {"token": token}, 200
