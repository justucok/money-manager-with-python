from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from functools import wraps
from datetime import datetime
from models.account import AccountModel

account_bp = Blueprint("accounts", __name__)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated_function

@account_bp.route('/')
@login_required
def index():
    accounts = AccountModel.all()
    today = datetime.today()
    return render_template("accounts/index.html", accounts=accounts, today=today)

@account_bp.route('/create')
@login_required
def create():
    return render_template("accounts/modal-account.html")

@account_bp.route('/add', methods=['GET', 'POST'])
@login_required
def add():
    if request.method == 'POST':
        name = request.form["name"]
        balance = request.form.get("balance", 0)
        
        AccountModel.add(name, balance)
        flash("Transaksi telah dihapus.", "info")
        return redirect(url_for('accounts.index'))
    return render_template("accounts/add.html")