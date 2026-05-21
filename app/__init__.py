from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config

db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)

    # Importar modelos
    from app.models import Usuario, Paciente, Medico, Especialidad, Cita

    migrate.init_app(app, db)
    login_manager.init_app(app)

    login_manager.login_view = "auth.login"
    login_manager.login_message = "Debe iniciar sesión para acceder."

    from app.models.usuario import Usuario

    @login_manager.user_loader
    def load_user(user_id):
        return Usuario.query.get(int(user_id))

    from app.routes.auth_routes import auth_bp
    from app.routes.especialidad_routes import especialidades_bp
    from app.routes.medico_routes import medicos_bp
    from app.routes.paciente_routes import pacientes_bp
    from app.routes.cita_routes import citas_bp
    from app.routes.reportes_routes import reportes_bp
    from app.routes.ia_routes import ia_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(especialidades_bp)
    app.register_blueprint(medicos_bp)
    app.register_blueprint(pacientes_bp)
    app.register_blueprint(citas_bp)
    app.register_blueprint(reportes_bp)
    app.register_blueprint(ia_bp)

    return app