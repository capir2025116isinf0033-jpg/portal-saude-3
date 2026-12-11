import os
import re
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from services.repository import collection_all, collection_get, collection_set, next_user_id

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def public_user(user):
    return {k: v for k, v in user.items() if k not in {"senha_hash", "password_hash"}}


def find_user(user_id):
    return collection_get("usuarios", user_id)


def find_by_email(email):
    email = email.strip().lower()
    return next((u for u in collection_all("usuarios") if u.get("email", "").lower() == email), None)


def validate_user(form, user_id=None, require_password=True):
    errors = []
    name = form.get("nome", "").strip()
    email = form.get("email", "").strip().lower()
    password = form.get("senha", "")
    if len(name) < 2: errors.append("Informe seu nome completo.")
    if not EMAIL_RE.match(email): errors.append("Informe um e-mail válido.")
    elif (found := find_by_email(email)) and str(found.get("id")) != str(user_id): errors.append("Este e-mail já está em uso.")
    if require_password or password:
        if len(password) < 6: errors.append("A senha deve ter ao menos 6 caracteres.")
        if password != form.get("confirmar", ""): errors.append("As senhas não conferem.")
    values = {"nome": name, "email": email, "idade": None, "sexo": form.get("sexo") if form.get("sexo") in ("m", "f") else None, "altura": None}
    try:
        values["idade"] = int(form.get("idade", "")) if form.get("idade", "").strip() else None
        if values["idade"] is not None and values["idade"] <= 0: raise ValueError
    except ValueError: errors.append("Informe uma idade válida.")
    try:
        values["altura"] = float(form.get("altura", "").replace(",", ".")) if form.get("altura", "").strip() else None
        if values["altura"] is not None and values["altura"] <= 0: raise ValueError
    except ValueError: errors.append("Informe uma altura válida.")
    return values, password, errors


def create_user(form, role="user"):
    values, password, errors = validate_user(form)
    if errors: return None, errors
    user_id = next_user_id()
    user = {"id": user_id, **values, "role": role, "ativo": True,
            "data_cadastro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "senha_hash": generate_password_hash(password, method="pbkdf2:sha256")}
    return collection_set("usuarios", user_id, user), []


def verify_login(email, password):
    user = find_by_email(email)
    if user and user.get("ativo", True) and check_password_hash(user.get("senha_hash", ""), password):
        return user
    return None


def ensure_initial_admin():
    """Cria o primeiro administrador apenas quando a coleção ainda está vazia."""
    if collection_all("usuarios"):
        return
    email = os.environ.get("ADMIN_EMAIL", "admin@portal.com")
    password = os.environ.get("ADMIN_PASSWORD", "admin123")
    user_id = next_user_id()
    collection_set("usuarios", user_id, {
        "id": user_id, "nome": "Administrador", "email": email,
        "idade": None, "sexo": None, "altura": None, "role": "admin",
        "ativo": True, "data_cadastro": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "senha_hash": generate_password_hash(password, method="pbkdf2:sha256")
    })
