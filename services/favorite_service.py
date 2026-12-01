
from repositories.json_repository import JsonRepository


class FavoriteService:
    def __init__(self, repository=None):
        self.repository = repository or JsonRepository()

    def get_favorites(self):
        return self.repository.get_all("favorites")

    def add_favorite(self, user_id, product_id):
        favorites = self.get_favorites()

        if any(
            favorite["user_id"] == user_id
            and favorite["product_id"] == product_id
            for favorite in favorites
        ):
            raise ValueError("El producto ya está en favoritos.")

        new_favorite = {
            "user_id": user_id,
            "product_id": product_id
        }

        return self.repository.add("favorites", new_favorite)

    def remove_favorite(self, user_id, product_id):
        removed_count = self.repository.remove(
            "favorites",
            lambda favorite:
                favorite["user_id"] == user_id
                and favorite["product_id"] == product_id
        )

        return removed_count
