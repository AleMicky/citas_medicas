from flask import Blueprint
from flask_login import login_required

from app.controllers.cita_controller import CitaController

citas_bp = Blueprint(
    "citas",
    __name__,
    url_prefix="/citas",
)


@citas_bp.route("/")
@login_required
def index():
    return CitaController.listar()


@citas_bp.route("/crear", methods=["GET", "POST"])
@login_required
def crear():
    return CitaController.crear()


@citas_bp.route("/<int:cita_id>/editar", methods=["GET", "POST"])
@login_required
def editar(cita_id):
    return CitaController.editar(cita_id)


@citas_bp.route("/<int:cita_id>/eliminar", methods=["POST"])
@login_required
def eliminar(cita_id):
    return CitaController.eliminar(cita_id)
