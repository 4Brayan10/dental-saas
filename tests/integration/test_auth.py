# tests/integration/test_auth.py
import pytest

@pytest.mark.integration
class TestAuthentication:

    def test_login_correcto(self, client, admin_user):
        r = client.post('/auth/login', data={
            'email':    'test_admin@dental.com',
            'password': 'TestPass123!'
        }, follow_redirects=True)
        assert r.status_code == 200
        assert b'Dashboard' in r.data

    def test_login_password_incorrecto(self, client, admin_user):
        # Asegurar que no hay sesión activa de tests anteriores
        client.get('/auth/logout')
        r = client.post('/auth/login', data={
            'email':    'test_admin@dental.com',
            'password': 'contrasenaMala'
        }, follow_redirects=True)
        assert r.status_code == 200
        # No debe ver el dashboard — sigue en login
        assert b'Ingresar' in r.data

    @pytest.mark.parametrize('email', [
        'noexiste@mail.com',
        '',
        'no-es-email',
    ])
    def test_login_emails_invalidos(self, client, email):
        """Regresión: distintos inputs inválidos nunca dan 500."""
        r = client.post('/auth/login',
                        data={'email': email, 'password': 'algo'},
                        follow_redirects=True)
        assert r.status_code != 500

    def test_logout_funciona(self, auth_client):
        r = auth_client.get('/auth/logout', follow_redirects=True)
        assert b'Sesi' in r.data  # "Sesión cerrada"