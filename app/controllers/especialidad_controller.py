from flask import render_template, request, redirect, url_for, flash

from app import db
from app.models.especialidad import Especialidad


class EspecialidadController:
    @staticmethod
    def listar():
        items = Especialidad.query.order_by(Especialidad.nombre).all()
        return render_template("especialidades/index.html", especialidades=items)

    @staticmethod
    def crear():
        if request.method == "POST":
            nombre = (request.form.get("nombre") or "").strip()
            descripcion = (request.form.get("descripcion") or "").strip() or None
            if not nombre:
                flash("El nombre es obligatorio.", "danger")
                return render_template("especialidades/form.html", especialidad=None)
            esp = Especialidad(nombre=nombre, descripcion=descripcion)
            db.session.add(esp)
            db.session.commit()
            flash("Especialidad creada correctamente.", "success")
            return redirect(url_for("especialidades.index"))
        return render_template("especialidades/form.html", especialidad=None)

    @staticmethod
    def editar(esp_id):
        esp = Especialidad.query.get_or_404(esp_id)
        if request.method == "POST":
            nombre = (request.form.get("nombre") or "").strip()
            descripcion = (request.form.get("descripcion") or "").strip() or None
            if not nombre:
                flash("El nombre es obligatorio.", "danger")
                return render_template("especialidades/form.html", especialidad=esp)
            esp.nombre = nombre
            esp.descripcion = descripcion
            db.session.commit()
            flash("Especialidad actualizada.", "success")
            return redirect(url_for("especialidades.index"))
        return render_template("especialidades/form.html", especialidad=esp)

    @staticmethod
    def eliminar(esp_id):
        esp = Especialidad.query.get_or_404(esp_id)
        if esp.medicos:
            flash("No se puede eliminar: hay médicos asociados a esta especialidad.", "warning")
            return redirect(url_for("especialidades.index"))
        db.session.delete(esp)
        db.session.commit()
        flash("Especialidad eliminada.", "info")
        return redirect(url_for("especialidades.index"))
