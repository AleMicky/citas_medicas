from flask import render_template, request, redirect, url_for, flash
from sqlalchemy.orm import joinedload

from app import db
from app.models.medico import Medico
from app.models.especialidad import Especialidad


class MedicoController:
    @staticmethod
    def listar():
        items = (
            Medico.query.options(joinedload(Medico.especialidad))
            .order_by(Medico.nombre)
            .all()
        )
        return render_template("medicos/index.html", medicos=items)

    @staticmethod
    def crear():
        especialidades = Especialidad.query.order_by(Especialidad.nombre).all()
        if request.method == "POST":
            nombre = (request.form.get("nombre") or "").strip()
            telefono = (request.form.get("telefono") or "").strip() or None
            esp_id = request.form.get("especialidad_id", type=int)
            if not nombre:
                flash("El nombre es obligatorio.", "danger")
                return render_template(
                    "medicos/form.html",
                    medico=None,
                    especialidades=especialidades,
                )
            if not esp_id or not Especialidad.query.get(esp_id):
                flash("Seleccione una especialidad válida.", "danger")
                return render_template(
                    "medicos/form.html",
                    medico=None,
                    especialidades=especialidades,
                )
            m = Medico(nombre=nombre, telefono=telefono, especialidad_id=esp_id)
            db.session.add(m)
            db.session.commit()
            flash("Médico registrado correctamente.", "success")
            return redirect(url_for("medicos.index"))
        return render_template(
            "medicos/form.html",
            medico=None,
            especialidades=especialidades,
        )

    @staticmethod
    def editar(medico_id):
        medico = Medico.query.get_or_404(medico_id)
        especialidades = Especialidad.query.order_by(Especialidad.nombre).all()
        if request.method == "POST":
            nombre = (request.form.get("nombre") or "").strip()
            telefono = (request.form.get("telefono") or "").strip() or None
            esp_id = request.form.get("especialidad_id", type=int)
            if not nombre:
                flash("El nombre es obligatorio.", "danger")
                return render_template(
                    "medicos/form.html",
                    medico=medico,
                    especialidades=especialidades,
                )
            if not esp_id or not Especialidad.query.get(esp_id):
                flash("Seleccione una especialidad válida.", "danger")
                return render_template(
                    "medicos/form.html",
                    medico=medico,
                    especialidades=especialidades,
                )
            medico.nombre = nombre
            medico.telefono = telefono
            medico.especialidad_id = esp_id
            db.session.commit()
            flash("Médico actualizado.", "success")
            return redirect(url_for("medicos.index"))
        return render_template(
            "medicos/form.html",
            medico=medico,
            especialidades=especialidades,
        )

    @staticmethod
    def eliminar(medico_id):
        medico = Medico.query.get_or_404(medico_id)
        if medico.citas:
            flash("No se puede eliminar: el médico tiene citas asignadas.", "warning")
            return redirect(url_for("medicos.index"))
        db.session.delete(medico)
        db.session.commit()
        flash("Médico eliminado.", "info")
        return redirect(url_for("medicos.index"))
