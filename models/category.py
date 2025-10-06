import requests
from config import BASE_URL

url = f"{BASE_URL}/categories"

class CategoryModel:

    @staticmethod
    def all():
        res = requests.get(url=url)
        print("DEBUG GET:", res.status_code, res.text)
        categories = res.json().get("categories", [])
        return [
            {
                "id": cat.get("id"),
                "category": cat.get("category"),
                "type": cat.get("type")
            }
            for cat in categories
        ]

    @staticmethod
    def add(category, type):
        new_data = {
            "category": {
                "category": category,
                "type": type
            }
        }
        res = requests.post(url=url, json=new_data)
        print("DEBUG POST:", res.status_code, res.text)
        data = res.json().get("category", {})
        return {
            "id": data.get("id"),
            "category": data.get("category"),
            "type": data.get("type")
        }
        
    @staticmethod
    def find(category_id):
        categories = CategoryModel.all()
        return next((c for c in categories if c["id"] == category_id), None)