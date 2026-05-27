from flask import Blueprint

appointments_bp = Blueprint('appointments', __name__, url_prefix='/appointments')

@appointments_bp.route('/')
def index():
    return "Lista de citas"

from app.blueprints.appointments import routes
