from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app.blueprints.patients import patients_bp
from app.blueprints.patients.forms import PatientForm
import app.services.patient_service as svc
from sqlalchemy.exc import IntegrityError
from app import db

@patients_bp.route('/')
@login_required
def index():
    search = request.args.get('q', '')
    page   = request.args.get('page', 1, type=int)
    pagination = svc.get_all_patients(search=search, page=page)
    return render_template('patients/index.html',
                           patients=pagination.items,
                           pagination=pagination, search=search)

@patients_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_patient():
    form = PatientForm()
    if form.validate_on_submit():
        try:
            patient = svc.create_patient(form.data, current_user.id)
            flash(f'Paciente {patient.full_name} registrado.', 'success')
            return redirect(url_for('patients.detail', id=patient.id))
        except IntegrityError:
            db.session.rollback()
            flash('Error: El correo electrónico ya está registrado por otro paciente.', 'danger')
    return render_template('patients/form.html', form=form, title='Nuevo paciente')

@patients_bp.route('/<int:id>')
@login_required
def detail(id):
    patient = svc.get_patient_or_404(id)
    return render_template('patients/detail.html', patient=patient)

@patients_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit_patient(id):
    patient = svc.get_patient_or_404(id)
    form    = PatientForm(obj=patient)
    if form.validate_on_submit():
        try:
            svc.update_patient(patient, form.data)
            flash('Paciente actualizado.', 'success')
            return redirect(url_for('patients.detail', id=patient.id))
        except IntegrityError:
            db.session.rollback()
            flash('Error: El correo electrónico ya está registrado por otro paciente.', 'danger')
    return render_template('patients/form.html', form=form,
                        title='Editar paciente', patient=patient)

# Útil para futuras mejoras y testing de API
@patients_bp.route('/api/search')
@login_required
def api_search():
    """Búsqueda de pacientes para autocompletar — retorna JSON."""
    term = request.args.get('q', '')
    patients = svc.get_all_patients(search=term, per_page=8).items
    return jsonify([{
        'id':    p.id,
        'name':  p.full_name,
        'phone': p.phone,
        'age':   p.age
    } for p in patients])