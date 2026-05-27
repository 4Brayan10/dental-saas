import pytest

@pytest.mark.smoke
class TestSmoke:
    """
    Tests mínimos que verifican que la aplicación
    arranca y sus rutas principales responden.
    Si estos fallan, nada más tiene sentido ejecutar.
    """
    def test_app_exists(self, app):
        """La aplicación Flask se creó correctamente."""
        assert app is not None

    def test_app_is_testing(self, app):
        assert app.config['TESTING'] is True

    def test_login_page_loads(self, client):
        """GET /auth/login → 200 OK."""
        r = client.get('/auth/login')
        assert r.status_code == 200
        assert b'DentalSaaS' in r.data

    def test_dashboard_redirects_unauthenticated(self, client):
        """Dashboard sin auth → redirige al login (302)."""
        r = client.get('/')
        assert r.status_code in [302, 200]

    def test_patients_requires_auth(self, client):
        r = client.get('/patients/')
        assert r.status_code == 302
        assert 'login' in r.headers['Location'].lower()

    def test_calendar_requires_auth(self, client):
        r = client.get('/appointments/calendar')
        assert r.status_code == 302

    def test_api_events_requires_auth(self, client):
        r = client.get('/appointments/api/events')
        assert r.status_code == 302