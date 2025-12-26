from flask import Flask, redirect, url_for
from flask_login import LoginManager
from config import config
from app.models import User


def create_app(config_name='default'):
    """Application Factory Pattern"""
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    # Inicializar Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Por favor, faça login para acessar esta página.'
    login_manager.login_message_category = 'error'

    @login_manager.user_loader
    def load_user(user_id):
        return User.get_by_id(int(user_id))

    # Registrar blueprints
    from app.auth import auth_bp
    from app.dashboard import dashboard_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(dashboard_bp)

    # Rota raiz
    @app.route('/')
    def index():
        return redirect(url_for('dashboard.index'))

    return app
