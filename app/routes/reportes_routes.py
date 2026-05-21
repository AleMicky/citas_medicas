from flask import Blueprint
from flask_login import login_required

from app.controllers.reportes_controller import ReportesController

reportes_bp = Blueprint(
    "reportes",
    __name__,
    url_prefix="/reportes",
)


@reportes_bp.route("/")
@login_required
def index():
    return ReportesController.index()


@reportes_bp.route("/tendencias")
@login_required
def tendencias():
    return ReportesController.tendencias()


@reportes_bp.route("/prediccion")
@login_required
def prediccion():
    return ReportesController.prediccion()
