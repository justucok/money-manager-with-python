from flask import Blueprint, render_template, request, redirect, url_for, session
from functools import wraps
from models.category import CategoryModel

category_bp = Blueprint("categories", __name__,)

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
