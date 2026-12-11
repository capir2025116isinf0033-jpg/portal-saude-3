from datetime import datetime
from flask import Blueprint, flash, g, redirect, render_template, request, session, url_for
from services.auth_service import find_user, public_user, validate_user
from services.health_service import metricas
from services.repository import collection_add, collection_all, collection_set
from utils.security import login_required, save_evolution_photo

bp = Blueprint("user", __name__)

@bp.get("/dashboard")
@login_required
def dashboard():
    user_id = session["user_id"]
    history = [h for h in collection_all("historico_medidas") if str(h.get("user_id")) == str(user_id)]
    history.sort(key=lambda item: item.get("data_registro", ""))
    goals = [m for m in collection_all("metas") if str(m.get("user_id")) == str(user_id) and m.get("ativo", True)]
    chart = {"labels": [h.get("data_registro", "")[:10] for h in history], "peso": [h.get("peso") for h in history], "gordura": [h.get("gordura") for h in history]}
    targets = {"peso": goals[-1].get("peso_alvo") if goals else None, "gordura": goals[-1].get("gordura_alvo") if goals else None}
    return render_template("dashboard.html", user=public_user(g.user), history=history[::-1], chart=chart, targets=targets, goals=goals)

@bp.post("/dashboard/medidas")
@login_required
def add_measurement():
    try:
        peso = float(request.form.get("peso", "").replace(",", ".")); idade = int(request.form.get("idade", "")); altura = float(request.form.get("altura", "").replace(",", "."))
        sexo = request.form.get("sexo")
        if peso <= 0 or idade <= 0 or altura <= 0 or sexo not in ("m", "f"): raise ValueError
        metrics = metricas(peso, altura, idade, sexo)
        history_id = f"hist_{session['user_id']}_{datetime.now().strftime('%Y%m%d%H%M%S%f')}"
        photo = save_evolution_photo(request.files.get("foto"), session["user_id"], history_id)
        record = {"historico_id": history_id, "user_id": session["user_id"], "peso": peso, "altura": altura, "idade": idade, "sexo": sexo, "periodicidade": request.form.get("periodicidade", "semanal"), "data_registro": datetime.now().isoformat(timespec="seconds"), "url_foto": photo, **metrics}
        collection_set("historico_medidas", history_id, record)
        flash("Medição e foto salvas com sucesso.", "ok")
    except (ValueError, TypeError) as error:
        flash(str(error) or "Confira os dados da medição.", "erro")
    return redirect(url_for("user.dashboard"))

@bp.post("/dashboard/metas")
@login_required
def add_goal():
    try:
        goal = {"user_id": session["user_id"], "peso_alvo": float(request.form.get("peso_alvo", "").replace(",", ".")) if request.form.get("peso_alvo") else None, "gordura_alvo": float(request.form.get("gordura_alvo", "").replace(",", ".")) if request.form.get("gordura_alvo") else None, "descricao": request.form.get("descricao", "Meta pessoal").strip(), "ativo": True, "data_registro": datetime.now().isoformat(timespec="seconds")}
        collection_add("metas", goal)
        flash("Meta adicionada.", "ok")
    except ValueError: flash("Informe valores numéricos válidos para a meta.", "erro")
    return redirect(url_for("user.dashboard"))

@bp.route("/perfil", methods=["GET", "POST"])
@login_required
def profile():
    if request.method == "POST":
        values, password, errors = validate_user(request.form, user_id=session["user_id"], require_password=False)
        if errors:
            for error in errors: flash(error, "erro")
        else:
            user = find_user(session["user_id"]); user.update(values)
            if password:
                from werkzeug.security import generate_password_hash
                user["senha_hash"] = generate_password_hash(password, method="pbkdf2:sha256")
            collection_set("usuarios", user["id"], user)
            session["nome"], session["email"] = user["nome"], user["email"]
            flash("Perfil atualizado.", "ok"); return redirect(url_for("user.profile"))
    return render_template("profile.html", user=public_user(g.user))

@bp.post("/perfil/desativar")
@login_required
def deactivate():
    user = find_user(session["user_id"]); user["ativo"] = False; collection_set("usuarios", user["id"], user); session.clear(); flash("Conta desativada.", "ok"); return redirect(url_for("public.index"))
