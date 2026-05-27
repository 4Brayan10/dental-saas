import pytest

@pytest.mark.security
class TestSecurity:

    @pytest.mark.parametrize('payload', [
        "' OR '1'='1",          # SQL injection básico
        '<script>alert(1)</script>',  # XSS
        'A' * 300,               # Overflow de campo
        'admin@dental.com;DROP TABLE users',
        '\x00\x1f\x7f',          # Caracteres de control
    ])
    def test_login_inputs_maliciosos(self, client, payload):
        """Inputs maliciosos no deben causar error 500."""
        r = client.post('/auth/login',
                        data={'email': payload, 'password': payload},
                        follow_redirects=True)
        assert r.status_code != 500
        assert b'Internal Server Error' not in r.data

    def test_xss_en_nombre_paciente(self, auth_client):
        """El nombre del paciente no debe ejecutarse como JS."""
        r = auth_client.post('/patients/new', data={
            'first_name': '<script>alert("xss")</script>',
            'last_name':  'Test',
            'phone':      '+59100000001',
        }, follow_redirects=True)
        # Jinja2 escapa automáticamente — no debe aparecer crudo
        assert b'<script>alert' not in r.data

    def test_rutas_admin_protegidas(self, client):
        """Un usuario no autenticado no puede acceder a rutas admin."""
        rutas = ['/patients/', '/appointments/calendar',
                '/admin/send-reminders']
        for ruta in rutas:
            r = client.get(ruta)
            assert r.status_code in [302, 403], \
                f"Ruta {ruta} debería requerir autenticación"

    def test_registro_solo_admin(self, client):
        """No se puede registrar usuario sin estar logueado."""
        r = client.post('/auth/register', data={
            'email': 'hacker@test.com', 'password': 'Hacker123!'
        })
        assert r.status_code == 302  # redirige al login