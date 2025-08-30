
from flask import Blueprint, render_template, redirect, url_for, request, flash
from flask_login import current_user, login_required
from .models import User, Role, ExchangeAccount, UserBalance
from .database import db
from wtforms import Form, StringField, FloatField, BooleanField, SelectField, validators

bp = Blueprint('admin', __name__, template_folder='templates')

def admin_required(f):
    from functools import wraps
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != Role.ADMIN:
            return redirect(url_for('views.login'))
        return f(*args, **kwargs)
    return wrapper

class FeeForm(Form):
    fee_pct = FloatField('Platform Fee %', [validators.NumberRange(min=0, max=1)])

class AccountForm(Form):
    user_id = SelectField('User', coerce=int)
    exchange = SelectField('Exchange', choices=[('binance','binance'),('okx','okx'),('bybit','bybit'),('bitget','bitget')])
    api_key = StringField('API Key', [validators.DataRequired()])
    api_secret = StringField('API Secret', [validators.DataRequired()])
    api_password = StringField('Passphrase')
    sandbox = BooleanField('Sandbox')

@bp.route('/')
@login_required
@admin_required
def dashboard():
    users = User.query.all()
    return render_template('dashboard_admin.html', users=users)

@bp.route('/fees', methods=['GET','POST'])
@login_required
@admin_required
def fees():
    form = FeeForm(request.form)
    if request.method == 'POST' and form.validate():
        for u in User.query.all():
            u.fee_pct = form.fee_pct.data
        db.session.commit()
        flash('Updated all users fee pct')
        return redirect(url_for('admin.dashboard'))
    return render_template('fees.html', form=form)

@bp.route('/accounts', methods=['GET','POST'])
@login_required
@admin_required
def accounts():
    form = AccountForm(request.form)
    form.user_id.choices = [(u.id, u.email) for u in User.query.all()]
    if request.method == 'POST' and form.validate():
        acc = ExchangeAccount(
            user_id=form.user_id.data,
            exchange=form.exchange.data,
            api_key=form.api_key.data,
            api_secret=form.api_secret.data,
            api_password=form.api_password.data or None,
            sandbox=form.sandbox.data
        )
        db.session.add(acc)
        db.session.commit()
        flash('Account saved')
        return redirect(url_for('admin.accounts'))
    accounts = ExchangeAccount.query.all()
    return render_template('accounts.html', form=form, accounts=accounts)
