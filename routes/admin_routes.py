from flask import Blueprint, flash, redirect, render_template, url_for
from services.auth_service import public_user
from services.repository import collection_all, collection_get, collection_set
from utils.security import admin_required

bp = Blueprint("admin", __name__)

@bp.get("/admin")
@admin_required
def dashboard():
    users = collection_all("usuarios")
    return render_template("admin_dashboard.html", usuarios=[public_user(u) for u in users], stats={"Total": len(users), "Ativos": sum(u.get("ativo", True) for u in users), "Inativos": sum(not u.get("ativo", True) for u in users), "Admins": sum(u.get("role") == "admin" for u in users)})

@bp.post("/admin/usuarios/<user_id>/status")
@admin_required
def toggle_status(user_id):
    user = collection_get("usuarios", user_id)
    if user:
        user["ativo"] = not user.get("ativo", True); collection_set("usuarios", user_id, user); flash("Status do usuário atualizado.", "ok")
    return redirect(url_for("admin.dashboard"))
