import pytest

@pytest.mark.integration
class TestPatientsCRUD:

    def test_lista_pacientes_autenticado(self, auth_client):
        r = auth_client.get('/patients/')
        assert r.status_code == 200

    def test_crear_paciente_valido(self, auth_client):
        r = auth_client.post('/patients/new', data={
            'first_name': 'María',
            'last_name':  'López',
            'phone':      '+59171234567',
            'email':      'maria@test.com',
        }, follow_redirects=True)
        assert r.status_code == 200
        assert 'María'.encode('utf-8') in r.data

    @pytest.mark.parametrize('datos', [
        {'first_name': '',    'last_name': 'Test', 'phone': '123'},
        {'first_name': 'Test', 'last_name': '',     'phone': '123'},
        {'first_name': 'A',    'last_name': 'B',     'phone': ''},
    ])
    def test_crear_paciente_datos_invalidos(self, auth_client, datos):
        """Regresión: campos requeridos vacíos nunca crean paciente."""
        r = auth_client.post('/patients/new', data=datos,
                            follow_redirects=True)
        assert r.status_code == 200
        assert b'registrado' not in r.data

    def test_api_busqueda_pacientes(self, auth_client):
        r = auth_client.get('/patients/api/search?q=mar')
        import json
        assert r.status_code == 200
        data = json.loads(r.data)
        assert isinstance(data, list)