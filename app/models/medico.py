from app import db

class Medico(db.Model):
    __tablename__ = "medicos"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    telefono = db.Column(db.String(20))
    especialidad_id = db.Column(
        db.Integer,
        db.ForeignKey("especialidades.id"),
        nullable=False
    )
    citas = db.relationship(
        "Cita",
        backref="medico",
        lazy=True
    )
    created_at = db.Column(db.DateTime, default=db.func.now())
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now())