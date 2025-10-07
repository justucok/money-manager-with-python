from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps
from models.budget import BudgetModel
from models.category import CategoryModel

budget_bp = Blueprint("budgets", __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function

# 🧾 INDEX — tampilkan semua data budget
@budget_bp.route("/")
@login_required
def index():
    # Ambil parameter query dari URL (?search=...&month=...)
    search = request.args.get("search", "").strip()
    month = request.args.get("month", "").strip()

    # Ambil semua data
    budgets = BudgetModel.all()

    # Filter berdasarkan category
    if search:
        budgets = [b for b in budgets if search.lower() in b["category"].lower()]

    # Filter berdasarkan month
    if month:
        budgets = [b for b in budgets if b["month"].lower() == month.lower()]

    # Kelompokkan per tahun
    budgets_by_year = {}
    for b in budgets:
        year = b["year"]
        if year not in budgets_by_year:
            budgets_by_year[year] = []
        budgets_by_year[year].append(b)

    return render_template(
        "budgets/index.html",
        budgets_by_year=budgets_by_year,
        search=search,
        month=month,
    )

# ➕ CREATE FORM
@budget_bp.route("/create")
@login_required
def create():
    categories = [c for c in CategoryModel.all() if c["type"].lower() == "expense"]
    return render_template("budgets/modal-budget.html", categories=categories)


# 💾 STORE — simpan data baru
@budget_bp.route("/store", methods=["POST"])
@login_required
def store():
    category = request.form.get("category")
    month = request.form.get("month")
    year = request.form.get("year")
    amount = request.form.get("amount")

    if not all([category, month, year, amount]):
        flash("Semua field harus diisi!", "error")
        return redirect(url_for("budgets.create"))

    new_budget = BudgetModel.add(category, month, year, amount)

    if not new_budget:
        flash("Gagal menambahkan data budget!", "error")
    else:
        flash("Budget berhasil ditambahkan!", "success")

    return redirect(url_for("budgets.index"))


# ✏️ EDIT FORM
@budget_bp.route("/edit/<int:budget_id>")
@login_required
def edit(budget_id):
    budgets = BudgetModel.all()
    budget = next((b for b in budgets if b["id"] == budget_id), None)
    if not budget:
        flash("Data budget tidak ditemukan!", "error")
        return redirect(url_for("budgets.index"))
    return render_template("budgets/edit.html", budget=budget)


# 🔁 UPDATE DATA
@budget_bp.route("/update/<int:budget_id>", methods=["POST"])
@login_required
def update(budget_id):
    category = request.form.get("category")
    month = request.form.get("month")
    year = request.form.get("year")
    amount = request.form.get("amount")

    updated = BudgetModel.update(budget_id, category, month, year, amount)
    if not updated:
        flash("Gagal memperbarui data!", "error")
    else:
        flash("Data budget berhasil diperbarui!", "success")
    return redirect(url_for("budgets.index"))
