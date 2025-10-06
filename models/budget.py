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

        # Ambil data JSON dari response
        data = res.json().get("categories", [])

        # Bentuk data agar rapi seperti tabel
        return [
            {
                "category": c.get("category"),
                "january": float(c.get("january", 0) or 0),
                "february": float(c.get("february", 0) or 0),
                "march": float(c.get("march", 0) or 0),
                "april": float(c.get("april", 0) or 0),
                "may": float(c.get("may", 0) or 0),
                "june": float(c.get("june", 0) or 0),
                "july": float(c.get("july", 0) or 0),
                "august": float(c.get("august", 0) or 0),
                "september": float(c.get("september", 0) or 0),
                "october": float(c.get("october", 0) or 0),
                "november": float(c.get("november", 0) or 0),
                "december": float(c.get("december", 0) or 0),
                "year": float(c.get("year", 0) or 0),
            }
            for c in data
        ]

    @staticmethod
    def filter_by_month(month_name: str):
        """Ambil hanya nilai total per bulan"""
        data = BudgetModel.all()
        return [
            {"category": d["category"], "amount": d.get(month_name.lower(), 0)}
            for d in data
        ]
        
    @staticmethod
    def add(category, january=0, february=0, march=0, april=0, may=0, june=0,
            july=0, august=0, september=0, october=0, november=0, december=0, year=0):
        """Tambah data budgeting baru"""
        new_data = {
            "budget": {
                "category": category,
                "january": float(str(january).replace(".", "").replace(",", "")),
                "february": float(str(february).replace(".", "").replace(",", "")),
                "march": float(str(march).replace(".", "").replace(",", "")),
                "april": float(str(april).replace(".", "").replace(",", "")),
                "may": float(str(may).replace(".", "").replace(",", "")),
                "june": float(str(june).replace(".", "").replace(",", "")),
                "july": float(str(july).replace(".", "").replace(",", "")),
                "august": float(str(august).replace(".", "").replace(",", "")),
                "september": float(str(september).replace(".", "").replace(",", "")),
                "october": float(str(october).replace(".", "").replace(",", "")),
                "november": float(str(november).replace(".", "").replace(",", "")),
                "december": float(str(december).replace(".", "").replace(",", "")),
                "year": float(str(year).replace(".", "").replace(",", "")),
            }
        }

        res = requests.post(url=url, json=new_data)
        print("DEBUG POST:", res.status_code, res.text)

        if res.status_code not in (200, 201):
            return None

        data = res.json().get("budget", {})
        return {
            "id": data.get("id"),
            "category": data.get("category"),
            "january": float(data.get("january", 0) or 0),
            "february": float(data.get("february", 0) or 0),
            "march": float(data.get("march", 0) or 0),
            "april": float(data.get("april", 0) or 0),
            "may": float(data.get("may", 0) or 0),
            "june": float(data.get("june", 0) or 0),
            "july": float(data.get("july", 0) or 0),
            "august": float(data.get("august", 0) or 0),
            "september": float(data.get("september", 0) or 0),
            "october": float(data.get("october", 0) or 0),
            "november": float(data.get("november", 0) or 0),
            "december": float(data.get("december", 0) or 0),
            "year": float(data.get("year", 0) or 0),
        }