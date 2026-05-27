import os
import logging
from datetime import datetime, timedelta
from app.models.appointment import Appointment
from app import db

logger = logging.getLogger(__name__)

# ── Selección de modo ────────────────────────────────────
WHATSAPP_MODE = os.environ.get('WHATSAPP_MODE', 'simulated')

def _send_whatsapp(phone: str, message: str) -> bool:
    """
    Función interna de envío.
    Modo 'simulated': imprime en consola (desarrollo).
    Modo 'twilio':    usa la API real de Twilio.
    """
    if WHATSAPP_MODE == 'simulated':
        # ──── MODO SIMULADO ────────────────────────────────────
        print(f"\n{'='*50}")
        print(f"📱 [WhatsApp SIMULADO] → {phone}")
        print(f"📨 Mensaje:\n{message}")
        print(f"🕐 Enviado: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*50}\n")
        logger.info(f"WhatsApp simulado → {phone}")
        return True

    elif WHATSAPP_MODE == 'twilio':
        # ──── MODO REAL (Twilio) ───────────────────────────────
        try:
            from twilio.rest import Client
            client = Client(
                os.environ['TWILIO_ACCOUNT_SID'],
                os.environ['TWILIO_AUTH_TOKEN']
            )
            client.messages.create(
                from_=f"whatsapp:{os.environ['TWILIO_WHATSAPP_FROM']}",
                to=f"whatsapp:{phone}",
                body=message
            )
            logger.info(f"WhatsApp enviado → {phone}")
            return True
        except Exception as e:
            logger.error(f"Error WhatsApp → {phone}: {e}")
            return False

# ── Mensajes predefinidos ────────────────────────────────
def _build_confirmation_msg(appointment) -> str:
    dt = appointment.date_time
    return (
        f"🦷 *DentalSaaS — Confirmación de cita*\n\n"
        f"Hola {appointment.patient.first_name}, su cita ha sido registrada:\n\n"
        f"📅 Fecha: {dt.strftime('%d/%m/%Y')}\n"
        f"🕐 Hora: {dt.strftime('%H:%M')}\n"
        f"🏥 Tratamiento: {appointment.treatment_type}\n\n"
        f"Por favor confirme su asistencia respondiendo SÍ.\n"
        f"Para cancelar responda NO."
    )

def _build_reminder_msg(appointment) -> str:
    dt = appointment.date_time
    return (
        f"🦷 *DentalSaaS — Recordatorio*\n\n"
        f"Hola {appointment.patient.first_name},\n"
        f"Le recordamos su cita *mañana {dt.strftime('%d/%m')}*"
        f" a las *{dt.strftime('%H:%M')}*.\n\n"
        f"🏥 {appointment.treatment_type}\n\n"
        f"Ante cualquier consulta contáctenos.\n¡Hasta pronto! 😊"
    )

# ── API pública del servicio ─────────────────────────────
def send_appointment_confirmation(appointment) -> bool:
    """Llamar justo después de crear una cita."""
    phone = appointment.patient.phone
    msg   = _build_confirmation_msg(appointment)
    ok    = _send_whatsapp(phone, msg)
    if ok:
        appointment.reminder_sent = True
        db.session.commit()
    return ok

def send_reminder(appointment) -> bool:
    """Recordatorio 24h antes — llamado por el scheduler."""
    msg = _build_reminder_msg(appointment)
    return _send_whatsapp(appointment.patient.phone, msg)

def send_pending_reminders():
    """
    Busca citas de mañana sin recordatorio enviado
    y les manda el mensaje. Se ejecuta diariamente.
    """
    tomorrow_start = datetime.now().replace(
        hour=0, minute=0, second=0) + timedelta(days=1)
    tomorrow_end   = tomorrow_start + timedelta(days=1)

    appointments = Appointment.query.filter(
        Appointment.date_time.between(tomorrow_start, tomorrow_end),
        Appointment.reminder_sent == False,
        Appointment.status.in_(['scheduled', 'confirmed'])
    ).all()

    sent = 0
    for appt in appointments:
        if send_reminder(appt):
            appt.reminder_sent = True
            sent += 1
    db.session.commit()
    logger.info(f"Recordatorios enviados: {sent}/{len(appointments)}")
    return sent