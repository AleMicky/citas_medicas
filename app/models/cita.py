from app import db

class Cita(db.Model):
    __tablename__ = "citas"

    id = db.Column(db.Integer, primary_key=True)
    fecha = db.Column( db.DateTime,  nullable=False, default=db.func.now())
    estado = db.Column( db.String(50),  default="Pendiente")
    paciente_id = db.Column(
        db.Integer,
        db.ForeignKey("pacientes.id"),
        nullable=False
    )
    medico_id = db.Column(
        db.Integer,
        db.ForeignKey("medicos.id"),
        nullable=False
    )

    created_at = db.Column(db.DateTime, default=db.func.now())
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now())