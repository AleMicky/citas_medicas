from flask import Blueprint
from flask_login import login_required

from app.controllers.especialidad_controller import EspecialidadController

especialidades_bp = Blueprint(
    "especialidades",
    __name__,
    url_prefix="/especialidades",
)


@especialidades_bp.route("/")
@login_required
def index():
    return EspecialidadController.listar()


@especialidades_bp.route("/crear", methods=["GET", "POST"])
@login_required
def crear():
    return EspecialidadController.crear()


@especialidades_bp.route("/<int:esp_id>/editar", methods=["GET", "POST"])
@login_required
def editar(esp_id):
    return EspecialidadController.editar(esp_id)


@especialidades_bp.route("/<int:esp_id>/eliminar", methods=["POST"])
@login_required
def eliminar(esp_id):
    return EspecialidadController.eliminar(esp_id)
