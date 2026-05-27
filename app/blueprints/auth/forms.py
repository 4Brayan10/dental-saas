from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Email, Length, EqualTo

class LoginForm(FlaskForm):
    email    = StringField('Correo', validators=[
                DataRequired(), Email()])
    password = PasswordField('Contraseña', validators=[
                DataRequired(), Length(min=6)])
    remember = BooleanField('Recordarme')
    submit   = SubmitField('Ingresar')

class RegisterForm(FlaskForm):
    first_name = StringField('Nombre', validators=[DataRequired(), Length(2,80)])
    last_name  = StringField('Apellido', validators=[DataRequired(), Length(2,80)])
    email      = StringField('Correo', validators=[DataRequired(), Email()])
    password   = PasswordField('Contraseña', validators=[
                    DataRequired(), Length(min=8)])
    confirm    = PasswordField('Confirmar', validators=[
                    EqualTo('password', message='Las contraseñas no coinciden')])
    submit     = SubmitField('Crear cuenta')