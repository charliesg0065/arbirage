
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user
from flask import request, redirect, url_for, render_template, flash, Blueprint
from werkzeug.security import generate_password_hash, check_password_hash
from .database import db
from .models import User, Role
from wtforms import Form, StringField, PasswordField, validators

login_manager = LoginManager()
login_manager.login_view = 'views.login'

class LoginForm(Form):
    email = StringField('Email', [validators.DataRequired(), validators.Length(max=255)])
    password = PasswordField('Password', [validators.DataRequired()])

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class UserProxy(User, UserMixin):
    @property
    def is_authenticated(self):
        return True

auth_bp = Blueprint('auth', __name__)

def get_user_by_email(email):
    return User.query.filter_by(email=email).first()

def create_user(email, password, role=Role.USER):
    u = User(email=email, password_hash=generate_password_hash(password), role=role)
    db.session.add(u)
    db.session.commit()
    return u

def verify_password(user, password):
    return check_password_hash(user.password_hash, password)
