from flask import Blueprint

patients_bp = Blueprint('patients', __name__, url_prefix='/patients')

# Import routes to register them
from . import routes
