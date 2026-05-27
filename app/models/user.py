from app import db, login_manager
from flask_login import UserMixin
from flask_bcrypt import Bcrypt
from datetime import datetime

bcrypt = Bcrypt()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id         = db.Column(db.Integer, primary_key=True)
    email      = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password   = db.Column(db.String(255), nullable=False)
    first_name = db.Column(db.String(80), nullable=False)
    last_name  = db.Column(db.String(80), nullable=False)
    role       = db.Column(db.String(20), default='staff')
    is_active  = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    patients   = db.relationship('Patient', backref='creator', lazy='dynamic')

    def set_password(self, raw: str):
        self.password = bcrypt.generate_password_hash(raw).decode('utf-8')

    def check_password(self, raw: str) -> bool:
        return bcrypt.check_password_hash(self.password, raw)

    @property
    def full_name(self): return f'{self.first_name} {self.last_name}'
    def is_admin(self): return self.role == 'admin'

@login_manager.user_loader
def load_user(user_id): return User.query.get(int(user_id))