import requests
from config import BASE_URL

url = f"{BASE_URL}/accounts"

class AccountModel:

    @staticmethod
    def all():
        res = requests.get(url=url)
        print("DEBUG GET:", res.status_code, res.text)
        accounts = res.json().get("accounts", [])
        return [
            {
                "id": acc.get("id"),
                "name": acc.get("name"),
                "balance": float(acc.get("balance", 0) or 0)
            }
            for acc in accounts
        ]

    @staticmethod
    def add(name,  balance):
        new_data = {
            "account": {
                "name": name,
                "balance": float(balance.replace(".", "").replace(",", "")),
            }
        }
        res = requests.post(url=url, json=new_data)
        print("DEBUG POST:", res.status_code, res.text)
        data = res.json().get("account", {})
        return {
            "id": data.get("id"),
            "name": data.get("name"),
            "balance": float(data.get("balance", 0) or 0)
        }

    @staticmethod
    def update_balance(account_id, new_balance):
        balance = {
            "account": {
                "balance": new_balance
            }
        }
        res = requests.put(url=f"{url}/{account_id}", json=balance)
        print("DEBUG PUT:", res.status_code, res.text)

        data = res.json().get("account", {})
        return {
            "id": data.get("id", account_id),  # fallback kalau Sheety tidak balikin id
            "name": data.get("name"),
            "balance": float(data.get("balance", new_balance) or 0)
        }