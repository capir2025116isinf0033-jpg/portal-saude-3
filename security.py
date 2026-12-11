import os
import secrets
from functools import wraps
from flask import abort, g, redirect, request, session, url_for
from config.settings import ALLOWED_IMAGE_EXTENSIONS, UPLOAD_ROOT


def login_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None:
            if request.accept_mimetypes.accept_html:
                return redirect(url_for("auth.login", next=request.path))
            abort(401)
        return view(*args, **kwargs)
    return wrapped


def admin_required(view):
    @wraps(view)
    def wrapped(*args, **kwargs):
        if g.user is None: abort(401)
        if session.get("role") != "admin": abort(403)
        return view(*args, **kwargs)
    return wrapped


def csrf_token():
    session.setdefault("csrf", secrets.token_hex(16))
    return session["csrf"]


def save_evolution_photo(file, user_id, history_id):
    if not file or not file.filename:
        raise ValueError("A foto corporal é obrigatória para registrar uma medição.")
    extension = file.filename.rsplit(".", 1)[-1].lower() if "." in file.filename else ""
    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        raise ValueError("Formato inválido. Use JPG, JPEG, PNG ou WEBP.")
    user_dir = os.path.join(UPLOAD_ROOT, str(user_id))
    os.makedirs(user_dir, exist_ok=True)
    filename = f"{history_id}.{extension}"
    file.save(os.path.join(user_dir, filename))
    return f"uploads/evolucao/{user_id}/{filename}"
