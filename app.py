
from flask import Flask
from flask_restful import Api

from controllers.auth_controller import AuthController
from controllers.products_controller import ProductsController
from controllers.categories_controller import CategoriesController
from controllers.favorites_controller import FavoritesController


app = Flask(__name__)
api = Api(app)

api.add_resource(AuthController, "/auth")

api.add_resource(
    ProductsController,
    "/products",
    "/products/<int:product_id>"
)

api.add_resource(
    CategoriesController,
    "/categories",
    "/categories/<int:category_id>"
)

api.add_resource(
    FavoritesController,
    "/favorites"
)


if __name__ == "__main__":
    app.run(debug=True)


