from app import db
from app.models.appointment import Appointment
from datetime import datetime, timedelta

def get_appointments_json(start=None, end=None, dentist_id=None):
    """Retorna citas como lista de eventos para FullCalendar.js"""
    q = Appointment.query
    if start:
        q = q.filter(Appointment.date_time >= start)
    if end:
        q = q.filter(Appointment.date_time <= end)
    if dentist_id:
        q = q.filter_by(created_by=dentist_id)
    return [a.to_calendar_event() for a in q.all()]

def create_appointment(data):
    appt = Appointment(
        patient_id=data['patient_id'],
        created_by=data['dentist_id'],
        date_time=data['date_time'],
        duration_min=data.get('duration_min', 30),
        treatment_type=data['treatment_type'],
        notes=data.get('notes', '')
    )
    db.session.add(appt)
    db.session.commit()
    # ── NUEVO: enviar confirmación por WhatsApp ──────────
    # try:
    #     notif.send_appointment_confirmation(appt)
    # except Exception as e:
    #     pass

    return appt

def update_appointment_datetime(appt_id, new_datetime):
    """Drag & drop del calendario — solo mueve la hora."""
    appt = Appointment.query.get_or_404(appt_id)
    appt.date_time = new_datetime
    db.session.commit()
    return appt

def change_status(appt_id, new_status):
    valid = ['scheduled', 'confirmed', 'completed', 'cancelled']
    if new_status not in valid:
        raise ValueError(f'Estado inválido. Opciones: {valid}')
    appt = Appointment.query.get_or_404(appt_id)
    appt.status = new_status
    db.session.commit()
    return appt