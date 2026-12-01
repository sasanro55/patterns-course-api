
from repositories.json_repository import JsonRepository


class ProductService:
    def __init__(self, repository=None):
        self.repository = repository or JsonRepository()

    def get_products(self):
        return self.repository.get_all("products")

    def get_product_by_id(self, product_id):
        products = self.get_products()

        return next(
            (product for product in products
             if product["id"] == product_id),
            None
        )

    def get_products_by_category(self, category):
        products = self.get_products()

        return [
            product for product in products
            if product.get("category", "").lower() == category.lower()
        ]

    def add_product(self, name, category, price):
        products = self.get_products()

        if any(
            product["name"].lower() == name.lower()
            for product in products
        ):
            raise ValueError("El producto ya existe.")

        new_id = max(
            (product["id"] for product in products),
            default=0
        ) + 1

        new_product = {
            "id": new_id,
            "name": name,
            "category": category,
            "price": price
        }

        return self.repository.add("products", new_product)
