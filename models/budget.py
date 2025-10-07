import requests
from config import BASE_URL

url = f"{BASE_URL}/budget"

class BudgetModel:
    
    @staticmethod
    def all():
        res = requests.get(url=url)
        print("DEBUG GET:", res.status_code, res.text)

        if res.status_code != 200:
            return []

        data = res.json().get("budget", [])  # disesuaikan dengan key JSON dari API

        return [
            {
                "id": b.get("id"),
                "category": b.get("category"),
                "month": b.get("month"),
                "year": int(b.get("year", 0) or 0),
                "amount": float(b.get("amount", 0) or 0),
            }
            for b in data
        ]

    @staticmethod
    def filter_by_month(month_name: str):
        data = BudgetModel.all()
        return [
            d for d in data if d.get("month", "").lower() == month_name.lower()
        ]

    @staticmethod
    def add(category, month, year, amount):
        new_data = {
            "budget": {
                "category": category,
                "month": month,
                "year": int(year),
                "amount": float(str(amount).replace(".", "").replace(",", "")),
            }
        }

        res = requests.post(url=url, json=new_data)
        print("DEBUG POST:", res.status_code, res.text)

        data = res.json().get("budget", {})
        return {
            "id": data.get("id"),
            "category": data.get("category"),
            "month": data.get("month"),
            "year": int(data.get("year", 0) or 0),
            "amount": float(data.get("amount", 0) or 0),
        }
        
    @staticmethod
    def update(budget_id, category, month, year, amount):
        update_data = {
            "budget": {
                "category": category,
                "month": month,
                "year": int(year),
                "amount": float(str(amount).replace(".", "").replace(",", "")),
            }
        }

        
        res = requests.put(f"{url}/{budget_id}", json=update_data)
        print("DEBUG PUT:", res.status_code, res.text)

        data = res.json().get("budget", {})
        return {
            "id": data.get("id"),
            "category": data.get("category"),
            "month": data.get("month"),
            "year": data.get("year"),
            "amount": float(data.get("amount", 0) or 0),
        }