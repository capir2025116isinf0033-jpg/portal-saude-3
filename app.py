from flask import Flask, g, session, abort, render_template, request
from config.settings import SECRET_KEY, MAX_CONTENT_LENGTH
from services.auth_service import find_user, ensure_initial_admin
from utils.security import csrf_token
from routes.public_routes import bp as public_bp
from routes.auth_routes import bp as auth_bp
from routes.user_routes import bp as user_bp
from routes.admin_routes import bp as admin_bp


def create_app():
    ensure_initial_admin()
    app = Flask(__name__)
    app.secret_key = SECRET_KEY
    app.config.update(MAX_CONTENT_LENGTH=MAX_CONTENT_LENGTH, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")

    @app.before_request
    def load_user_and_check_csrf():
        csrf_token()
        g.user = find_user(session.get("user_id")) if session.get("user_id") else None
        if g.user and not g.user.get("ativo", True):
            session.clear(); g.user = None
        if g.user:
            session["nome"], session["email"], session["role"] = g.user["nome"], g.user["email"], g.user.get("role", "user")
        if request.method == "POST" and session.get("csrf") != request.form.get("csrf_token", ""):
            abort(400, "Sessão expirada ou formulário inválido.")

    @app.context_processor
    def inject_globals():
        return {"csrf_token": csrf_token}

    @app.errorhandler(400)
    def bad_request(error): return render_template("erro.html", code=400, message=str(error.description)), 400
    @app.errorhandler(401)
    def unauthorized(error): return render_template("erro.html", code=401, message="Faça login para acessar esta página."), 401
    @app.errorhandler(403)
    def forbidden(error): return render_template("erro.html", code=403, message="Acesso permitido apenas para administradores."), 403
    @app.errorhandler(404)
    def not_found(error): return render_template("erro.html", code=404, message="A página não foi encontrada."), 404
    @app.errorhandler(413)
    def too_large(error): return render_template("erro.html", code=413, message="A imagem deve ter no máximo 5 MB."), 413

    app.register_blueprint(public_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(admin_bp)
    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
