from flask_wtf import FlaskForm
from wtforms import (SelectField, DateTimeLocalField,
                    IntegerField, TextAreaField, SubmitField)
from wtforms.validators import DataRequired, NumberRange, Optional
from app.models.appointment import Appointment

class AppointmentForm(FlaskForm):
    patient_id     = SelectField('Paciente', coerce=int,
                                validators=[DataRequired()])
    dentist_id     = SelectField('Odontólogo', coerce=int,
                                validators=[DataRequired()])
    date_time      = DateTimeLocalField('Fecha y hora',
                                        format='%Y-%m-%dT%H:%M',
                                        validators=[DataRequired()])
    duration_min   = SelectField('Duración', coerce=int,
                                choices=[(15,'15 min'),(30,'30 min'),
                                        (45,'45 min'),(60,'1 hora'),
                                        (90,'1:30 h'),(120,'2 horas')])
    treatment_type = SelectField('Tratamiento',
                                choices=[(t,t.replace('_',' ').title())
                                        for t in Appointment.TREATMENT_TYPES],
                                validators=[DataRequired()])
    notes          = TextAreaField('Notas adicionales', validators=[Optional()])
    submit         = SubmitField('Guardar cita')