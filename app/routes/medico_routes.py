from flask import Blueprint
from flask_login import login_required

from app.controllers.medico_controller import MedicoController

medicos_bp = Blueprint(
    "medicos",
    __name__,
    url_prefix="/medicos",
)


@medicos_bp.route("/")
@login_required
def index():
    return MedicoController.listar()


@medicos_bp.route("/crear", methods=["GET", "POST"])
@login_required
def crear():
    return MedicoController.crear()


@medicos_bp.route("/<int:medico_id>/editar", methods=["GET", "POST"])
@login_required
def editar(medico_id):
    return MedicoController.editar(medico_id)


@medicos_bp.route("/<int:medico_id>/eliminar", methods=["POST"])
@login_required
def eliminar(medico_id):
    return MedicoController.eliminar(medico_id)
