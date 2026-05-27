from app import db
from app.models.patient import Patient
from sqlalchemy import or_

def get_all_patients(search=None, page=1, per_page=20):
    """Lista paginada con búsqueda opcional."""
    q = Patient.query.filter_by(is_active=True)
    if search:
        term = f'%{search}%'
        q = q.filter(or_(
            Patient.first_name.ilike(term),
            Patient.last_name.ilike(term),
            Patient.phone.ilike(term)
        ))
    return q.order_by(Patient.last_name).paginate(
        page=page, per_page=per_page, error_out=False)

def get_patient_or_404(patient_id):
    return Patient.query.get_or_404(patient_id)

def create_patient(form_data, created_by):
    # Convert empty strings to None for unique fields
    email_val = form_data.get('email')
    if not email_val:
        email_val = None

    patient = Patient(
        first_name=form_data['first_name'],
        last_name=form_data['last_name'],
        phone=form_data['phone'],
        email=email_val,
        created_by=created_by
    )
    
    if form_data.get('birth_date'):
        patient.date_of_birth = form_data['birth_date']
        
    notes = form_data.get('medical_notes') or ''
    if form_data.get('allergies'):
        notes = f"{notes}\n\n--- Alergias ---\n{form_data['allergies']}".strip()
    if notes:
        patient.notes = notes

    db.session.add(patient)
    db.session.commit()
    return patient

def update_patient(patient, form_data):
    for field, value in form_data.items():
        if field in ['birth_date', 'allergies', 'medical_notes']:
            continue
            
        # Convert empty strings to None for unique fields like email
        if field == 'email' and not value:
            value = None
            
        if hasattr(patient, field):
            setattr(patient, field, value)
            
    if 'birth_date' in form_data:
        patient.date_of_birth = form_data['birth_date']
        
    notes = form_data.get('medical_notes') or ''
    if form_data.get('allergies'):
        notes = f"{notes}\n\n--- Alergias ---\n{form_data['allergies']}".strip()
    patient.notes = notes

    db.session.commit()
    return patient

def soft_delete_patient(patient):
    """Soft delete: no borrar datos médicos, solo desactivar."""
    patient.is_active = False
    db.session.commit()