from app import db
from datetime import datetime, date

class Patient(db.Model):
    __tablename__ = 'patients'

    id           = db.Column(db.Integer, primary_key=True)
    first_name   = db.Column(db.String(80), nullable=False)
    last_name    = db.Column(db.String(80), nullable=False)
    email        = db.Column(db.String(120), unique=True, nullable=True)
    phone        = db.Column(db.String(20), nullable=True)
    date_of_birth = db.Column(db.Date, nullable=True)
    address      = db.Column(db.String(200), nullable=True)
    notes        = db.Column(db.Text, nullable=True)
    is_active    = db.Column(db.Boolean, default=True)
    created_at   = db.Column(db.DateTime, default=datetime.utcnow)
    created_by   = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    appointments = db.relationship('Appointment', backref='patient', lazy='dynamic')

    @property
    def full_name(self):
        return f'{self.first_name} {self.last_name}'

    @property
    def age(self):
        """Calcula la edad en años a partir de date_of_birth."""
        if not self.date_of_birth:
            return None
        today = date.today()
        dob = self.date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    @property
    def birth_date(self):
        return self.date_of_birth

    @birth_date.setter
    def birth_date(self, value):
        self.date_of_birth = value

    @property
    def medical_notes(self):
        if not self.notes: return ""
        return self.notes.split("\n\n--- Alergias ---\n")[0].strip()

    @medical_notes.setter
    def medical_notes(self, value):
        allergies = self.allergies
        self.notes = f"{value or ''}\n\n--- Alergias ---\n{allergies or ''}".strip()

    @property
    def allergies(self):
        if not self.notes: return ""
        parts = self.notes.split("\n\n--- Alergias ---\n")
        if len(parts) > 1:
            return parts[1].strip()
        return ""

    @allergies.setter
    def allergies(self, value):
        medical_notes = self.medical_notes
        self.notes = f"{medical_notes or ''}\n\n--- Alergias ---\n{value or ''}".strip()

    def __repr__(self):
        return f'<Patient {self.full_name}>'
