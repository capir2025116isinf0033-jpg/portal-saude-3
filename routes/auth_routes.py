from flask import Blueprint, flash, redirect, render_template, request, session, url_for, g
from services.auth_service import create_user, verify_login

bp = Blueprint("auth", __name__)

@bp.route("/register", methods=["GET", "POST"])
def register():
    if g.user: return redirect(url_for("user.dashboard"))
    if request.method == "POST":
        user, errors = create_user(request.form)
        if user:
            session.clear(); session.update(user_id=user["id"], nome=user["nome"], email=user["email"], role=user["role"])
            flash("Conta criada com sucesso!", "ok")
            return redirect(url_for("user.dashboard"))
        for error in errors: flash(error, "erro")
    return render_template("register.html", form=request.form)

@bp.route("/login", methods=["GET", "POST"])
def login():
    email = request.form.get("email", "")
    if request.method == "POST":
        user = verify_login(email, request.form.get("senha", ""))
        if user:
            session.clear(); session.update(user_id=user["id"], nome=user["nome"], email=user["email"], role=user.get("role", "user"))
            return redirect(request.args.get("next") or url_for("user.dashboard"))
        flash("E-mail, senha incorretos ou conta desativada.", "erro")
    return render_template("login.html", email=email)

@bp.post("/logout")
def logout():
    session.clear(); flash("Você saiu da sua conta.", "ok"); return redirect(url_for("public.index"))
