
from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.security import check_password_hash
from .auth import LoginForm, get_user_by_email, verify_password
from .models import User, Role, Position, Order, FundingSnapshot, UserBalance
from .database import db
from .services.reporting import user_pnl_ts, admin_overview
from .services.orders import manual_close_position

bp = Blueprint('views', __name__, template_folder='templates')

@bp.route('/login', methods=['GET','POST'])
def login():
    form = LoginForm(request.form)
    if request.method == 'POST' and form.validate():
        u = get_user_by_email(form.email.data)
        if not u or not verify_password(u, form.password.data):
            flash('Invalid credentials')
        else:
            login_user(u, remember=True)
            return redirect(url_for('views.dashboard'))
    return render_template('login.html', form=form)

@bp.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('views.login'))

@bp.route('/')
@login_required
def dashboard():
    if current_user.role == Role.ADMIN:
        overview = admin_overview()
        return render_template('dashboard_admin.html', **overview)
    else:
        series = user_pnl_ts(current_user.id)
        return render_template('dashboard_user.html', series=series)

@bp.route('/history')
@login_required
def history():
    if current_user.role == Role.ADMIN:
        positions = Position.query.order_by(Position.opened_at.desc()).limit(200).all()
    else:
        positions = Position.query.filter_by(user_id=current_user.id).order_by(Position.opened_at.desc()).limit(200).all()
    return render_template('history.html', positions=positions)

@bp.route('/force-close/<int:position_id>', methods=['POST'])
@login_required
def force_close(position_id):
    ok, msg = manual_close_position(position_id)
    flash(msg)
    return redirect(url_for('views.history'))

@bp.route('/api/user/series')
@login_required
def api_user_series():
    return jsonify(user_pnl_ts(current_user.id))

@bp.route('/api/admin/overview')
@login_required
def api_admin_overview():
    return jsonify(admin_overview())
