from flask import Blueprint
from flask_login import login_required

from app.controllers.paciente_controller import PacienteController

pacientes_bp = Blueprint(
    "pacientes",
    __name__,
    url_prefix="/pacientes",
)


@pacientes_bp.route("/")
@login_required
def index():
    return PacienteController.listar()


@pacientes_bp.route("/crear", methods=["GET", "POST"])
@login_required
def crear():
    return PacienteController.crear()


@pacientes_bp.route("/<int:paciente_id>/editar", methods=["GET", "POST"])
@login_required
def editar(paciente_id):
    return PacienteController.editar(paciente_id)


@pacientes_bp.route("/<int:paciente_id>/eliminar", methods=["POST"])
@login_required
def eliminar(paciente_id):
    return PacienteController.eliminar(paciente_id)
