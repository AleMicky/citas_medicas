from sqlalchemy.exc import IntegrityError

from flask import render_template, request, redirect, url_for, flash

from app import db
from app.models.paciente import Paciente


class PacienteController:
    @staticmethod
    def listar():
        items = Paciente.query.order_by(Paciente.nombre).all()
        return render_template("pacientes/index.html", pacientes=items)

    @staticmethod
    def crear():
        if request.method == "POST":
            nombre = (request.form.get("nombre") or "").strip()
            ci = (request.form.get("ci") or "").strip() or None
            telefono = (request.form.get("telefono") or "").strip() or None
            direccion = (request.form.get("direccion") or "").strip() or None
            if not nombre:
                flash("El nombre es obligatorio.", "danger")
                return render_template("pacientes/form.html", paciente=None)
            p = Paciente(nombre=nombre, ci=ci, telefono=telefono, direccion=direccion)
            db.session.add(p)
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("Ya existe un paciente con esa cédula de identidad.", "danger")
                return render_template("pacientes/form.html", paciente=None)
            flash("Paciente registrado correctamente.", "success")
            return redirect(url_for("pacientes.index"))
        return render_template("pacientes/form.html", paciente=None)

    @staticmethod
    def editar(paciente_id):
        paciente = Paciente.query.get_or_404(paciente_id)
        if request.method == "POST":
            nombre = (request.form.get("nombre") or "").strip()
            ci = (request.form.get("ci") or "").strip() or None
            telefono = (request.form.get("telefono") or "").strip() or None
            direccion = (request.form.get("direccion") or "").strip() or None
            if not nombre:
                flash("El nombre es obligatorio.", "danger")
                return render_template("pacientes/form.html", paciente=paciente)
            paciente.nombre = nombre
            paciente.ci = ci
            paciente.telefono = telefono
            paciente.direccion = direccion
            try:
                db.session.commit()
            except IntegrityError:
                db.session.rollback()
                flash("Ya existe otro paciente con esa cédula de identidad.", "danger")
                return render_template("pacientes/form.html", paciente=paciente)
            flash("Paciente actualizado.", "success")
            return redirect(url_for("pacientes.index"))
        return render_template("pacientes/form.html", paciente=paciente)

    @staticmethod
    def eliminar(paciente_id):
        paciente = Paciente.query.get_or_404(paciente_id)
        if paciente.citas:
            flash("No se puede eliminar: el paciente tiene citas registradas.", "warning")
            return redirect(url_for("pacientes.index"))
        db.session.delete(paciente)
        db.session.commit()
        flash("Paciente eliminado.", "info")
        return redirect(url_for("pacientes.index"))
