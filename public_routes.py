from flask import Blueprint, render_template, request
from services.health_service import metricas

bp = Blueprint("public", __name__)

@bp.get("/")
def index():
    result = None
    if request.args.get("peso") and request.args.get("altura") and request.args.get("idade"):
        try:
            result = metricas(float(request.args["peso"].replace(",", ".")), float(request.args["altura"].replace(",", ".")), int(request.args["idade"]), request.args.get("sexo", "m"))
        except (ValueError, ZeroDivisionError):
            result = None
    return render_template("index.html", result=result, form=request.args)

@bp.get("/sobre")
def about():
    return render_template("about.html")
