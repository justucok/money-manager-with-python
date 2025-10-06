from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime
from functools import wraps
from models.transaction import TransactionModel
from models.account import AccountModel
from models.category import CategoryModel
from config import GSHEET_URL

transaction_bp = Blueprint("transactions", __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function

@transaction_bp.route('/')
@login_required
def index():
    # Ambil semua transaksi
    records = TransactionModel.all()

    # Ambil bulan dari query string (format YYYY-MM), default current month
    month = request.args.get("month")
    if not month:
        month = datetime.now().strftime("%Y-%m")  # current month
    
    # Filter records berdasarkan bulan
    filtered = []
    for r in records:
        if "date" in r and r["date"]:  
            # Pastikan format tanggal sama (YYYY-MM-DD)
            record_month = r["date"][:7]  # ambil YYYY-MM
            if record_month == month:
                filtered.append(r)

    # Hitung balance dari filtered
    balances = TransactionModel.calculate_balance(filtered)
    

    return render_template(
        "transactions/index.html",
        records=filtered,
        balances=balances,
        current_month=month,
        gsheet_url= GSHEET_URL
    )

@transaction_bp.route('/create')
@login_required
def create():
    accounts = AccountModel.all()
    categories = CategoryModel.all()
    return render_template("transactions/create.html", accounts = accounts, categories = categories)

@transaction_bp.route('/store', methods=["POST"])
def store():
    trans_type = request.form["type"].lower()   # "income" / "expense"
    category_id = int(request.form["category"]) # gunakan id category
    amount = float(request.form["amount"])
    account_name = request.form["account"]
    note = request.form["note"]

    # 🔎 Ambil kategori dari DB
    category = CategoryModel.find(category_id)
    if not category:
        flash("Kategori tidak ditemukan!", "error")
        return redirect(url_for("transactions.index"))

    # ✅ Validasi: type transaksi harus sama dengan type category
    if category["type"].lower() != trans_type:
        flash(f"Kategori '{category['category']}' hanya berlaku untuk transaksi {category['type']}.", "error")
        return redirect(url_for("transactions.index"))

    # 1️⃣ Simpan transaksi
    TransactionModel.add(trans_type, category["category"], amount, account_name, note)

    # 2️⃣ Update balance akun
    accounts = AccountModel.all()
    account = next((a for a in accounts if a["name"] == account_name), None)

    if account:
        current_balance = float(account.get("balance", 0))

        if trans_type == "income":
            new_balance = current_balance + amount
        else:  # expense
            new_balance = current_balance - amount

        AccountModel.update_balance(account["id"], new_balance)
    flash("Transaksi berhasil ditambahkan!", "success")
    return redirect(url_for('transactions.index'))

@transaction_bp.route('/delete/<int:transaction_id>', methods=["POST"])
def delete(transaction_id):
    # Ambil transaksi dulu
    transaction = TransactionModel.get(transaction_id)
    if not transaction:
        return redirect(url_for("transactions.index"))

    account_name = transaction.get("account")
    amount = float(transaction.get("amount", 0))
    trans_type = transaction.get("type")

    # Cari akun terkait
    accounts = AccountModel.all()
    account = next((a for a in accounts if a.get("name") == account_name), None)

    if account:
        current_balance = float(account.get("balance", 0))

        # Jika transaksi income → hapus = kurangi balance
        if trans_type == "income":
            new_balance = current_balance - amount
        else:  # expense → hapus = tambahkan balance
            new_balance = current_balance + amount

        AccountModel.update_balance(account["id"], new_balance)

    # Baru hapus transaksi
    TransactionModel.delete(transaction_id)
    flash("Transaksi telah dihapus.", "info")
    return redirect(url_for("transactions.index"))

