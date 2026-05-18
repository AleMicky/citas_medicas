from flask import render_template, request, redirect, url_for, flash
from flask_login import login_user, logout_user

from app import db
from app.models.usuario import Usuario

class AuthController:

    @staticmethod
    def login():
        if request.method == "POST":

            email = request.form.get("email")
            password = request.form.get("password")

            usuario = Usuario.query.filter_by(email=email).first()

            if usuario and usuario.check_password(password):

                login_user(usuario)

                flash("Bienvenido", "success")

                return redirect(url_for("auth.dashboard"))

            flash("Credenciales incorrectas", "danger")

        return render_template("auth/login.html")

    @staticmethod
    def register():

        if request.method == "POST":

            nombre = request.form.get("nombre")
            email = request.form.get("email")
            password = request.form.get("password")

            existe = Usuario.query.filter_by(email=email).first()

            if existe:
                flash("El correo ya existe", "warning")
                return redirect(url_for("auth.register"))

            usuario = Usuario(
                nombre=nombre,
                email=email
            )

            usuario.set_password(password)

            db.session.add(usuario)
            db.session.commit()

            flash("Usuario registrado correctamente", "success")

            return redirect(url_for("auth.login"))

        return render_template("auth/register.html")

    @staticmethod
    def logout():

        logout_user()

        flash("Sesión cerrada", "info")

        return redirect(url_for("auth.login"))