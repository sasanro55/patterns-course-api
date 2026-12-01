
from flask import request
from flask_restful import Resource
from services.product_service import ProductService
from utils.auth_decorators import token_required


class ProductsController(Resource):
    def __init__(self):
        self.product_service = ProductService()

    @token_required
    def get(self, product_id=None):
        category = request.args.get("category")

        if category:
            return self.product_service.get_products_by_category(category), 200

        if product_id is not None:
            product = self.product_service.get_product_by_id(product_id)

            if product is None:
                return {"message": "Product not found"}, 404

            return product, 200

        return self.product_service.get_products(), 200

    @token_required
    def post(self):
        data = request.get_json(silent=True) or {}

        name = data.get("name")
        category = data.get("category")
        price = data.get("price")

        if not name or not category or price is None:
            return {
                "message": "Name, category and price are required"
            }, 400

        try:
            price = float(price)

            if price < 0:
                return {"message": "Price cannot be negative"}, 400

            product = self.product_service.add_product(
                name,
                category,
                price
            )

            return {
                "message": "Product added successfully",
                "product": product
            }, 201

        except ValueError as error:
            return {"message": str(error)}, 400
