from flask import render_template
from flask_login import login_required
from app.blueprints.dashboard import dashboard_bp
from app.models.patient import Patient
from app.models.appointment import Appointment
from datetime import datetime, date
from app.services.notification_service import send_pending_reminders
@dashboard_bp.route('/')
@login_required
def index():
    today = date.today()
    stats = {
        'total_patients'   : Patient.query.filter_by(is_active=True).count(),
        'appointments_today': Appointment.query.filter(
            Appointment.date_time >= datetime.combine(today, datetime.min.time()),
            Appointment.date_time <  datetime.combine(today, datetime.max.time())
        ).count(),
        'pending'          : Appointment.query.filter_by(status='scheduled').count(),
        'completed_month'  : Appointment.query.filter(
            Appointment.status == 'completed',
            Appointment.date_time >= datetime(today.year, today.month, 1)
        ).count(),
    }
    #return render_template('dashboard/index.html', stats=stats)
    # Agregar dentro de la función index() del dashboard
    today_appointments = Appointment.query.filter(
        Appointment.date_time >= datetime.combine(today, datetime.min.time()),
        Appointment.date_time <  datetime.combine(today, datetime.max.time())
    ).order_by(Appointment.date_time).all()

    return render_template('dashboard/index.html',
                        stats=stats,
                        today_appointments=today_appointments)  # ← agregar

@dashboard_bp.route('/admin/send-reminders')
@login_required
def trigger_reminders():
    if not current_user.is_admin():
        return jsonify({'error': 'Acceso denegado'}), 403
    sent = send_pending_reminders()
    return jsonify({
        'success': True,
        'message': f'{sent} recordatorios enviados'
    })


