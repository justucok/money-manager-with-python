from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from functools import wraps
from models.category import CategoryModel

category_bp = Blueprint(
    "categories",
    __name__,
)


def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)

    return decorated_function


@category_bp.route("/")
@login_required
def index():
    categories = CategoryModel.all()
    return render_template("categories/index.html", categories=categories)


@category_bp.route("/create")
@login_required
def create():
    return render_template("categories/modal-category.html")


@category_bp.route("/store", methods=["POST"])
@login_required
def store():
    category = request.form.get("category")
    main_group = request.form.get("maingroup")
    type = request.form.get("type")
    if not all([category, main_group, type]):
        flash("Semua field harus diisi!", "error")
        return redirect(url_for("budgets.create"))

    new_category = CategoryModel.add(category, main_group, type)

    if not new_category:
        flash("Gagal menambahkan data budget!", "error")
    else:
        flash("Budget berhasil ditambahkan!", "success")

    return redirect(url_for("budgets.index"))
