from app import db
from datetime import datetime, timedelta

class Appointment(db.Model):
    __tablename__ = 'appointments'

    TREATMENT_TYPES = [
        'revision_general',
        'limpieza',
        'extraccion',
        'endodoncia',
        'ortodoncia',
        'implante',
        'blanqueamiento',
        'otro'
    ]

    id             = db.Column(db.Integer, primary_key=True)
    patient_id     = db.Column(db.Integer, db.ForeignKey('patients.id'), nullable=False)
    date_time      = db.Column(db.DateTime, nullable=False)
    duration_min   = db.Column(db.Integer, default=30)
    treatment_type = db.Column(db.String(100), nullable=True)
    status         = db.Column(db.String(20), default='scheduled')  # scheduled, confirmed, completed, cancelled
    notes          = db.Column(db.Text, nullable=True)
    created_at     = db.Column(db.DateTime, default=datetime.utcnow)
    created_by     = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    def _calculate_end(self):
        return self.date_time + timedelta(minutes=self.duration_min or 30)

    def to_calendar_event(self) -> dict:
        status_colors = {
            'scheduled':  '#3788d8',
            'confirmed':  '#28a745',
            'completed':  '#6c757d',
            'cancelled':  '#dc3545',
        }
        return {
            'id':    self.id,
            'title': f'{self.patient.full_name} — {self.treatment_type}',
            'start': self.date_time.isoformat(),
            'end':   self._calculate_end().isoformat(),
            'color': status_colors.get(self.status, '#3788d8'),
            'extendedProps': {
                'patient_id': self.patient_id,
                'status':     self.status,
                'notes':      self.notes,
            }
        }

    def __repr__(self):
        return f'<Appointment {self.id} - {self.date_time}>'