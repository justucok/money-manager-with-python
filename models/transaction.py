import requests
from datetime import datetime
from config import BASE_URL


url = f"{BASE_URL}/transactions"

class TransactionModel:    

    @staticmethod
    def all():
        res = requests.get(url=url)
        # print("DEBUG GET:", res.status_code, res.text)
        records = res.json().get("transactions", [])
        # pastikan semua record punya id
        return [
            {
                "id": rec.get("id"),
                "date": rec.get("date"),
                "type": rec.get("type"),
                "category": rec.get("category"),
                "amount": rec.get("amount"),
                "account": rec.get("account"),
                "description": rec.get("description")
            }
            for rec in records
        ]

    @staticmethod
    def add(trans_type, category, amount, account, description=""):
        date = datetime.now().strftime("%Y-%m-%d")
        body = {
            "transaction": {
                "date": date,
                "type": trans_type,
                "category": category,
                "amount": amount,
                "account": account,
                "description": description,
            }
        }
        res = requests.post(url=url, json=body)
        print("DEBUG POST TRANSACTION:", res.status_code, res.text)

        # Sheety balikan data transaction + id
        data = res.json().get("transaction", {})
        return {
            "id": data.get("id"),  # tambahkan id
            "date": data.get("date"),
            "type": data.get("type"),
            "category": data.get("category"),
            "amount": data.get("amount"),
            "account": data.get("account"),
            "description": data.get("description")
        }
        
    
        
    @staticmethod
    def get(transaction_id):
        res = requests.get(f"{url}/{transaction_id}")
        return res.json().get("transaction")

    @staticmethod
    def calculate_balance(records):
        balances = {}
        total_balance = 0

        for rec in records:
            acc = rec.get("account", "Unknown")  # kalau kosong → "Unknown"
            amt = float(rec.get("amount", 0) or 0)
            trans_type = rec.get("type", "").lower()

            # Pemasukan
            if trans_type in ("income", "pemasukan"):
                balances[acc] = balances.get(acc, 0) + amt
                total_balance += amt
            # Pengeluaran
            elif trans_type in ("expense", "pengeluaran"):
                balances[acc] = balances.get(acc, 0) - amt
                total_balance -= amt
            else:
                # Kalau type tidak jelas, dianggap pengeluaran
                balances[acc] = balances.get(acc, 0) - amt
                total_balance -= amt

        # Tambahkan total saldo semua akun
        balances["__total__"] = total_balance
        return balances
    
    @staticmethod
    def delete(transaction_id):
        res = requests.delete(f"{url}/{transaction_id}")
        print("DEBUG DELETE:", res.status_code, res.text)
        return res.status_code == 200
