from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_bcrypt import Bcrypt
from flask_wtf.csrf import CSRFProtect
from app.config import config

db            = SQLAlchemy()
login_manager = LoginManager()
bcrypt        = Bcrypt()
csrf          = CSRFProtect()

def create_app(config_name: str = 'default') -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config[config_name])

    db.init_app(app)
    login_manager.init_app(app)
    bcrypt.init_app(app)
    csrf.init_app(app)

    login_manager.login_view            = 'auth.login'
    login_manager.login_message         = 'Por favor inicia sesión.'
    login_manager.login_message_category = 'warning'

    from app.blueprints.auth import auth_bp
    from app.blueprints.patients import patients_bp
    from app.blueprints.appointments import appointments_bp
    from app.blueprints.dashboard import dashboard_bp

    app.register_blueprint(auth_bp,         url_prefix='/auth')
    app.register_blueprint(patients_bp,     url_prefix='/patients')
    app.register_blueprint(appointments_bp, url_prefix='/appointments')
    app.register_blueprint(dashboard_bp,    url_prefix='/')

    with app.app_context():
        from app.models import user, patient, appointment
        db.create_all()
        _seed_admin_user()
    
    # En app/__init__.py — dentro de create_app(), antes del return:
    if config_name == 'development':
        from apscheduler.schedulers.background import BackgroundScheduler
        from app.services.notification_service import send_pending_reminders

        scheduler = BackgroundScheduler()
        scheduler.add_job(
            func=lambda: app.app_context().push() or send_pending_reminders(),
            trigger='cron',
            hour=9,          # Ejecutar cada día a las 9:00 AM
            minute=0,
            id='daily_reminders'
        )
        scheduler.start()


    return app

def _seed_admin_user():
    from app.models.user import User
    try:
        existing = User.query.filter_by(email='admin@dental.com').first()
        if not existing:
            print('🔍 Creando usuario admin...')
            admin = User(email='admin@dental.com',
                        first_name='Admin', last_name='Sistema', role='admin')
            admin.set_password('Admin1234!')
            db.session.add(admin)
            db.session.commit()
            print('✅ Admin creado: admin@dental.com / Admin1234!')
        else:
            print('ℹ️ Admin ya existe')
    except Exception as e:
        db.session.rollback()
        print(f'❌ ERROR: {e}')
    finally:
        db.session.close()