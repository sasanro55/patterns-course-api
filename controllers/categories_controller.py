
from flask import request
from flask_restful import Resource
from services.category_service import CategoryService
from utils.auth_decorators import token_required


class CategoriesController(Resource):
    def __init__(self):
        self.category_service = CategoryService()

    @token_required
    def get(self, category_id=None):
        if category_id is not None:
            category = self.category_service.get_category_by_id(category_id)

            if category is None:
                return {"message": "Category not found"}, 404

            return category, 200

        return self.category_service.get_categories(), 200

    @token_required
    def post(self):
        data = request.get_json(silent=True) or {}
        name = data.get("name")

        if not isinstance(name, str) or not name.strip():
            return {"message": "Category name is required"}, 400

        try:
            category = self.category_service.add_category(name.strip())

            return {
                "message": "Category added successfully",
                "category": category
            }, 201

        except ValueError as error:
            return {"message": str(error)}, 400

    @token_required
    def delete(self):
        data = request.get_json(silent=True) or {}
        name = data.get("name")

        if not isinstance(name, str) or not name.strip():
            return {"message": "Category name is required"}, 400

        removed_count = self.category_service.remove_category(name.strip())

        if removed_count == 0:
            return {"message": "Category not found"}, 404

        return {"message": "Category removed successfully"}, 200
