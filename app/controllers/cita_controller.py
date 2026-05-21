from datetime import datetime

from flask import render_template, request, redirect, url_for, flash
from sqlalchemy.orm import joinedload

from app import db
from app.models.cita import Cita
from app.models.paciente import Paciente
from app.models.medico import Medico

ESTADOS_CITA = ("Pendiente", "Confirmada", "Cancelada", "Completada")


class CitaController:
    @staticmethod
    def listar():
        items = (
            Cita.query.options(
                joinedload(Cita.paciente),
                joinedload(Cita.medico).joinedload(Medico.especialidad),
            )
            .order_by(Cita.fecha.desc())
            .all()
        )
        return render_template("citas/index.html", citas=items)

    @staticmethod
    def _parse_fecha(valor):
        if not valor:
            return None
        try:
            return datetime.fromisoformat(valor)
        except ValueError:
            return None

    @staticmethod
    def crear():
        pacientes = Paciente.query.order_by(Paciente.nombre).all()
        medicos = (
            Medico.query.options(joinedload(Medico.especialidad))
            .order_by(Medico.nombre)
            .all()
        )
        if request.method == "POST":
            fecha_raw = request.form.get("fecha")
            estado = (request.form.get("estado") or "Pendiente").strip()
            paciente_id = request.form.get("paciente_id", type=int)
            medico_id = request.form.get("medico_id", type=int)
            fecha = CitaController._parse_fecha(fecha_raw)
            if not fecha:
                flash("Indique una fecha y hora válidas.", "danger")
                return render_template(
                    "citas/form.html",
                    cita=None,
                    pacientes=pacientes,
                    medicos=medicos,
                    estados=ESTADOS_CITA,
                )
            if estado not in ESTADOS_CITA:
                estado = "Pendiente"
            if not paciente_id or not Paciente.query.get(paciente_id):
                flash("Seleccione un paciente válido.", "danger")
                return render_template(
                    "citas/form.html",
                    cita=None,
                    pacientes=pacientes,
                    medicos=medicos,
                    estados=ESTADOS_CITA,
                )
            if not medico_id or not Medico.query.get(medico_id):
                flash("Seleccione un médico válido.", "danger")
                return render_template(
                    "citas/form.html",
                    cita=None,
                    pacientes=pacientes,
                    medicos=medicos,
                    estados=ESTADOS_CITA,
                )
            c = Cita(
                fecha=fecha,
                estado=estado,
                paciente_id=paciente_id,
                medico_id=medico_id,
            )
            db.session.add(c)
            db.session.commit()
            flash("Cita creada correctamente.", "success")
            return redirect(url_for("citas.index"))
        return render_template(
            "citas/form.html",
            cita=None,
            pacientes=pacientes,
            medicos=medicos,
            estados=ESTADOS_CITA,
        )

    @staticmethod
    def editar(cita_id):
        cita = Cita.query.get_or_404(cita_id)
        pacientes = Paciente.query.order_by(Paciente.nombre).all()
        medicos = (
            Medico.query.options(joinedload(Medico.especialidad))
            .order_by(Medico.nombre)
            .all()
        )
        if request.method == "POST":
            fecha_raw = request.form.get("fecha")
            estado = (request.form.get("estado") or "Pendiente").strip()
            paciente_id = request.form.get("paciente_id", type=int)
            medico_id = request.form.get("medico_id", type=int)
            fecha = CitaController._parse_fecha(fecha_raw)
            if not fecha:
                flash("Indique una fecha y hora válidas.", "danger")
                return render_template(
                    "citas/form.html",
                    cita=cita,
                    pacientes=pacientes,
                    medicos=medicos,
                    estados=ESTADOS_CITA,
                )
            if estado not in ESTADOS_CITA:
                estado = "Pendiente"
            if not paciente_id or not Paciente.query.get(paciente_id):
                flash("Seleccione un paciente válido.", "danger")
                return render_template(
                    "citas/form.html",
                    cita=cita,
                    pacientes=pacientes,
                    medicos=medicos,
                    estados=ESTADOS_CITA,
                )
            if not medico_id or not Medico.query.get(medico_id):
                flash("Seleccione un médico válido.", "danger")
                return render_template(
                    "citas/form.html",
                    cita=cita,
                    pacientes=pacientes,
                    medicos=medicos,
                    estados=ESTADOS_CITA,
                )
            cita.fecha = fecha
            cita.estado = estado
            cita.paciente_id = paciente_id
            cita.medico_id = medico_id
            db.session.commit()
            flash("Cita actualizada.", "success")
            return redirect(url_for("citas.index"))
        return render_template(
            "citas/form.html",
            cita=cita,
            pacientes=pacientes,
            medicos=medicos,
            estados=ESTADOS_CITA,
        )

    @staticmethod
    def eliminar(cita_id):
        cita = Cita.query.get_or_404(cita_id)
        db.session.delete(cita)
        db.session.commit()
        flash("Cita eliminada.", "info")
        return redirect(url_for("citas.index"))
