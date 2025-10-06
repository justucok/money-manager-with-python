from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from datetime import datetime
from functools import wraps
from models.transaction import TransactionModel
from models.account import AccountModel
from models.category import CategoryModel
from models.expense import ExpenseModel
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
            record_month = r["date"][:7]  # ambil YYYY-MM
            if record_month == month:
                filtered.append(r)

    # Urutkan berdasarkan tanggal terbaru (descending)
    filtered.sort(key=lambda x: datetime.strptime(x["date"], "%Y-%m-%d"), reverse=True)

    # Pisahkan income dan expense
    incomes = [r for r in filtered if r["type"] == "income"]
    expenses = [r for r in filtered if r["type"] == "expense"]

    # Hitung balance dari filtered
    balances = TransactionModel.calculate_balance(filtered)
    
    return render_template(
        "transactions/index.html",
        records=filtered,
        incomes=incomes,
        expenses=expenses,
        balances=balances,
        current_month=month,
        gsheet_url=GSHEET_URL
    )

@transaction_bp.route('/create-income')
@login_required
def createIncome():
    accounts = AccountModel.all()
    # hanya ambil kategori dengan type income
    categories = [c for c in CategoryModel.all() if c["type"].lower() == "income"]
    trans_type = "income"
    placeholder = "Pemasukannya dari mana? Kamu daper pemasukan apa?"
    
    
    return render_template(
        "transactions/create.html",
        accounts=accounts,
        categories=categories,
        trans_type=trans_type,
        placeholder=placeholder
    )


@transaction_bp.route('/create-expense')
@login_required
def createExpense():
    accounts = AccountModel.all()
    # hanya ambil kategori dengan type expense
    categories = [c for c in CategoryModel.all() if c["type"].lower() == "expense"]
    trans_type = "expense"
    placeholder = "Belinya dimana? Kamu beli apa?"
    
    return render_template(
        "transactions/create.html",
        accounts=accounts,
        categories=categories,
        trans_type=trans_type,
        placeholder=placeholder
    )


@transaction_bp.route('/store', methods=["POST"])
@login_required
def store():
    trans_type = request.form["type"].lower()   # "income" / "expense"
    category = request.form["category"] # gunakan id category
    amount = float(request.form["amount"])
    account_name = request.form["account"]
    description = request.form["description"]

    # Simpan transaksi langsung (tanpa validasi type, karena sudah difilter di form)
    TransactionModel.add(
        trans_type,
        category,
        amount,
        account_name,
        description,
    )


    # Update saldo akun
    accounts = AccountModel.all()
    account = next((a for a in accounts if a["name"] == account_name), None)

    if account:
        current_balance = float(account.get("balance", 0))
        new_balance = (
            current_balance + amount
            if trans_type == "income"
            else current_balance - amount
        )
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

