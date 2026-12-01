
from flask import request
from flask_restful import Resource
from services.favorite_service import FavoriteService
from utils.auth_decorators import token_required


class FavoritesController(Resource):
    def __init__(self):
        self.favorite_service = FavoriteService()

    @token_required
    def get(self):
        return self.favorite_service.get_favorites(), 200

    @token_required
    def post(self):
        data = request.get_json(silent=True) or {}

        user_id = data.get("user_id")
        product_id = data.get("product_id")

        if user_id is None or product_id is None:
            return {
                "message": "User ID and product ID are required"
            }, 400

        try:
            user_id = int(user_id)
            product_id = int(product_id)

            if user_id <= 0 or product_id <= 0:
                return {
                    "message": "IDs must be positive integers"
                }, 400

            favorite = self.favorite_service.add_favorite(
                user_id,
                product_id
            )

            return {
                "message": "Product added to favorites",
                "favorite": favorite
            }, 201

        except ValueError as error:
            return {"message": str(error)}, 400

    @token_required
    def delete(self):
        data = request.get_json(silent=True) or {}

        user_id = data.get("user_id")
        product_id = data.get("product_id")

        if user_id is None or product_id is None:
            return {
                "message": "User ID and product ID are required"
            }, 400

        try:
            user_id = int(user_id)
            product_id = int(product_id)

            removed_count = self.favorite_service.remove_favorite(
                user_id,
                product_id
            )

            if removed_count == 0:
                return {"message": "Favorite not found"}, 404

            return {
                "message": "Product removed from favorites"
            }, 200

        except ValueError as error:
            return {"message": str(error)}, 400
