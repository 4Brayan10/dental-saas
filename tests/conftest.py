import pytest
from app import create_app, db
from app.models.user import User
from app.models.patient import Patient
from app.models.appointment import Appointment
from datetime import datetime, timedelta

@pytest.fixture(scope='session')
def app():
    """Crea una instancia de la app con config de testing."""
    application = create_app('testing')
    with application.app_context():
        db.create_all()
        yield application
        db.drop_all()

@pytest.fixture(scope='session')
def client(app):
    """Flask test client — simula requests HTTP sin servidor real."""
    return app.test_client()

@pytest.fixture(scope='function')
def db_session(app):
    """BD limpia por cada test — evita contaminación entre pruebas."""
    with app.app_context():
        yield db
        db.session.rollback()

@pytest.fixture(scope='session')
def admin_user(app):
    """Usuario admin para tests que requieren autenticación."""
    with app.app_context():
        user = User(
            email='test_admin@dental.com',
            first_name='Test',
            last_name='Admin',
            role='admin'
        )
        user.set_password('TestPass123!')
        db.session.add(user)
        db.session.commit()
        yield user

@pytest.fixture(scope='function')
def auth_client(client, admin_user):
    """Client ya autenticado — para tests que requieren login."""
    client.post('/auth/login', data={
        'email':    'test_admin@dental.com',
        'password': 'TestPass123!'
    }, follow_redirects=True)
    yield client
    client.get('/auth/logout')

@pytest.fixture
def sample_patient(app, admin_user):
    """Paciente de prueba reutilizable."""
    with app.app_context():
        p = Patient(
            first_name='Juan', last_name='Pérez',
            phone='+59170000000', created_by=admin_user.id
        )
        db.session.add(p)
        db.session.commit()
        yield p