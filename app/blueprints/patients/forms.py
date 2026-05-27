# app/blueprints/patients/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, DateField, SubmitField
from wtforms.validators import DataRequired, Optional, Length, Email

class PatientForm(FlaskForm):
    first_name    = StringField('Nombre',      validators=[DataRequired(), Length(2,80)])
    last_name     = StringField('Apellido',    validators=[DataRequired(), Length(2,80)])
    phone         = StringField('Teléfono',   validators=[DataRequired(), Length(7,20)])
    email         = StringField('Correo',     validators=[Optional(), Email()])
    birth_date    = DateField('Fecha de nacimiento', validators=[Optional()])
    allergies     = TextAreaField('Alergias',   validators=[Optional(), Length(max=500)])
    medical_notes = TextAreaField('Notas médicas', validators=[Optional(), Length(max=2000)])
    submit        = SubmitField('Guardar paciente')