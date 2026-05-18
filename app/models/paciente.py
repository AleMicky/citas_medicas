from app import db

class Paciente(db.Model):
    __tablename__ = "pacientes"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    ci = db.Column(db.String(20), unique=True)
    telefono = db.Column(db.String(20))
    direccion = db.Column(db.String(255))
    citas = db.relationship(
        "Cita",
        backref="paciente",
        lazy=True
    )
    created_at = db.Column(db.DateTime, default=db.func.now())
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now())