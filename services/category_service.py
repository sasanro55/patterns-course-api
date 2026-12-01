
from repositories.json_repository import JsonRepository


class CategoryService:
    def __init__(self, repository=None):
        self.repository = repository or JsonRepository()

    def get_categories(self):
        return self.repository.get_all("categories")

    def get_category_by_id(self, category_id):
        categories = self.get_categories()

        return next(
            (category for category in categories
             if category["id"] == category_id),
            None
        )

    def add_category(self, name):
        categories = self.get_categories()

        if any(
            category["name"].lower() == name.lower()
            for category in categories
        ):
            raise ValueError("La categoría ya existe.")

        new_id = max(
            (category["id"] for category in categories),
            default=0
        ) + 1

        new_category = {
            "id": new_id,
            "name": name
        }

        return self.repository.add("categories", new_category)

    def remove_category(self, name):
        removed_count = self.repository.remove(
            "categories",
            lambda category: category["name"].lower() == name.lower()
        )

        return removed_count
