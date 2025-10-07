from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from config import USERS

auth_bp = Blueprint("auth", __name__)

@auth_bp.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = USERS.get(username)
        if user and user["password"] == password:
            session["user"] = {"username": username, "role": user["role"]}
            flash("Login berhasil!", "success")
            print(session)
            return redirect(url_for("transactions.index"))  # redirect ke halaman utama
        else:
            flash("Username atau password salah!", "error")

    return render_template("auth/signin.html")


@auth_bp.route("/logout")
def logout():
    session.pop("user", None)
    flash("Anda telah logout.", "info")
    return redirect(url_for("auth.login"))