
import json
from pathlib import Path


class JsonRepository:
    def __init__(self, file_path="db.json"):
        self.file_path = Path(file_path)

    def _load_data(self):
        try:
            with self.file_path.open("r", encoding="utf-8") as file:
                return json.load(file)
        except FileNotFoundError:
            raise FileNotFoundError(
                f"No se encontró el archivo: {self.file_path}"
            )
        except json.JSONDecodeError as error:
            raise ValueError("El archivo JSON no tiene un formato válido.") from error

    def _save_data(self, data):
        with self.file_path.open("w", encoding="utf-8") as file:
            json.dump(data, file, indent=4, ensure_ascii=False)

    def get_all(self, collection):
        data = self._load_data()
        return data.get(collection, [])

    def add(self, collection, item):
        data = self._load_data()
        data.setdefault(collection, []).append(item)
        self._save_data(data)
        return item

    def remove(self, collection, condition):
        data = self._load_data()
        items = data.get(collection, [])

        remaining_items = [
            item for item in items if not condition(item)
        ]

        removed_count = len(items) - len(remaining_items)
        data[collection] = remaining_items
        self._save_data(data)

        return removed_count
