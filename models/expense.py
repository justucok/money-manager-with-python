import requests
from datetime import datetime
from config import BASE_URL

url = f"{BASE_URL}/expenses"

class ExpenseModel:
    
    @staticmethod
    def add(description, category, amount, account):
        date = datetime.now().strftime("%Y-%m-%d")
        body = {
            "expense": {
                "date": date,
                "description": description,
                "category": category,
                "amount": amount,
                "account": account,
            }
        }
        res = requests.post(url=url, json=body)
        print("DEBUG POST EXPENSE:", res.status_code, res.text)