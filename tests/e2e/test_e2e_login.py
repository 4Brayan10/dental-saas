# tests/e2e/conftest.py — fixture del driver de Selenium
import pytest
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager

BASE_URL = "http://localhost:5000"

@pytest.fixture(scope='session')
def driver():
    options = Options()
    options.add_argument('--headless')         # sin ventana visual
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--window-size=1280,800')

    service = Service(ChromeDriverManager().install())
    driver  = webdriver.Chrome(service=service, options=options)
    driver.implicitly_wait(5)  # espera máx 5s por elementos
    yield driver
    driver.quit()

# tests/e2e/test_e2e_login.py
import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

BASE_URL = "http://localhost:5000"

def _login(driver, email='admin@dental.com', password='Admin1234!'):
    """Helper: navegar al login y autenticarse."""
    driver.get(f"{BASE_URL}/auth/login")
    wait = WebDriverWait(driver, 10)
    # Esperar que cargue el formulario
    email_field = wait.until(EC.presence_of_element_located((By.ID, 'email')))
    email_field.clear()
    email_field.send_keys(email)
    pw_field = driver.find_element(By.ID, 'password')
    pw_field.clear()
    pw_field.send_keys(password)
    # WTForms SubmitField renderiza <input type="submit">, no <button>
    driver.find_element(By.CSS_SELECTOR, 'input[type=submit]').click()

@pytest.mark.e2e
class TestLoginE2E:

    def test_titulo_pagina_login(self, driver):
        driver.get(f"{BASE_URL}/auth/login")
        assert 'DentalSaaS' in driver.title

    def test_login_exitoso_redirige_dashboard(self, driver):
        _login(driver)
        wait = WebDriverWait(driver, 10)
        # Esperar a que cargue el dashboard
        wait.until(EC.presence_of_element_located(
            (By.XPATH, "//*[contains(text(), 'Dashboard')]")
        ))
        assert 'Dashboard' in driver.page_source

    def test_login_fallido_muestra_error(self, driver):
        # Cerrar sesión primero
        driver.get(f"{BASE_URL}/auth/logout")
        # Intentar login con credenciales incorrectas
        # Password >= 6 chars para pasar la validación del form
        _login(driver, email='malo@mail.com', password='wrongpass')
        wait = WebDriverWait(driver, 10)
        wait.until(EC.presence_of_element_located((By.ID, 'email')))
        # Debe seguir en la página de login
        assert 'login' in driver.current_url or 'Ingresar' in driver.page_source

    def test_navegacion_sidebar_pacientes(self, driver):
        # Autenticarse primero
        _login(driver)
        wait = WebDriverWait(driver, 10)
        wait.until(EC.presence_of_element_located(
            (By.PARTIAL_LINK_TEXT, 'Pacientes')
        ))
        driver.find_element(By.PARTIAL_LINK_TEXT, 'Pacientes').click()
        wait.until(EC.url_contains('/patients'))
        assert '/patients' in driver.current_url

    def test_calendario_carga_fullcalendar(self, driver):
        driver.get(f"{BASE_URL}/appointments/calendar")
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.CLASS_NAME, 'fc'))
        )
        assert driver.find_element(By.CLASS_NAME, 'fc').is_displayed()