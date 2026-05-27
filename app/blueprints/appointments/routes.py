from flask import jsonify, request, render_template, flash, redirect, url_for
import json
from flask_login import login_required, current_user
from app.blueprints.appointments import appointments_bp
import app.services.appointment_service as svc
from datetime import datetime
from app.blueprints.appointments.forms import AppointmentForm
from app.models.patient import Patient
from app.models.user import User
from flask_login import current_user

# ── API: eventos para FullCalendar ─────────────────────
@appointments_bp.route('/api/events')
@login_required
def api_events():
    start = request.args.get('start')
    end   = request.args.get('end')
    events = svc.get_appointments_json(start=start, end=end)
    return jsonify(events)

# ── API: mover cita (drag & drop) ──────────────────────
@appointments_bp.route('/<int:id>/move', methods=['POST'])
@login_required
def move_appointment(id):
    data    = request.get_json()
    new_dt  = datetime.fromisoformat(data['date_time'])
    appt    = svc.update_appointment_datetime(id, new_dt)
    return jsonify({'success': True, 'id': appt.id})

# ── API: cambiar estado ────────────────────────────────
@appointments_bp.route('/<int:id>/status', methods=['POST'])
@login_required
def update_status(id):
    data = request.get_json()
    try:
        appt = svc.change_status(id, data['status'])
        return jsonify({'success': True, 'status': appt.status})
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

# ── VISTA: calendario principal ────────────────────────
@appointments_bp.route('/calendar')
@login_required
def calendar():
    return render_template('appointments/calendar.html')



@appointments_bp.route('/new', methods=['GET', 'POST'])
@login_required
def new_appointment():
    form = AppointmentForm()

    # Poblar selects con datos de la BD
    patients = Patient.query.filter_by(is_active=True).order_by(
                Patient.last_name).all()
    dentists = User.query.filter(User.role.in_(['admin', 'dentist']),
                                User.is_active==True).all()

    form.patient_id.choices = [(p.id, p.full_name) for p in patients]
    form.dentist_id.choices = [(d.id, d.full_name) for d in dentists]

    # Pre-seleccionar paciente si viene de su ficha
    patient_id = request.args.get('patient_id', type=int)
    if patient_id and request.method == 'GET':
        form.patient_id.data = patient_id

    if form.validate_on_submit():
        appt = svc.create_appointment({
            'patient_id':    form.patient_id.data,
            'dentist_id':    form.dentist_id.data,
            'date_time':     form.date_time.data,
            'duration_min':  form.duration_min.data,
            'treatment_type':form.treatment_type.data,
            'notes':         form.notes.data,
        })
        flash(f'Cita creada y confirmación enviada por WhatsApp ✅', 'success')
        return redirect(url_for('appointments.calendar'))

    patients_json = json.dumps([
        {'id': p.id, 'name': p.full_name, 'phone': p.phone or ''}
        for p in patients
    ])
    return render_template('appointments/form.html',
                        form=form, patients=patients,
                        patients_json=patients_json)