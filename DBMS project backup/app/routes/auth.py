from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from app.models import User, db
from app.routes.utils import login_required, get_current_user


auth_bp = Blueprint('auth', __name__)


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        user = User.query.filter_by(email=email).first()
        if user and user.check_password(password):
            session.clear()
            session['user_id'] = user.user_id
            flash('Welcome back to FinSight AI.', 'success')
            return redirect(url_for('dashboard.dashboard'))
        flash('Invalid credentials. Please try again.', 'danger')
    return render_template('login.html')


@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        if not name or not email or not password or password != confirm_password:
            flash('Complete all fields and ensure passwords match.', 'warning')
            return render_template('register.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered. Please login.', 'warning')
            return render_template('register.html')
        user = User(name=name, email=email)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        session['user_id'] = user.user_id
        flash('Account created successfully. Welcome to FinSight AI!', 'success')
        return redirect(url_for('dashboard.dashboard'))
    return render_template('register.html')


@auth_bp.route('/logout')
@login_required
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    user = get_current_user()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip().lower()
        password = request.form.get('password', '').strip()
        if email != user.email and User.query.filter_by(email=email).first():
            flash('Email is already in use.', 'warning')
            return redirect(url_for('auth.profile'))
        user.name = name or user.name
        user.email = email or user.email
        if password:
            user.set_password(password)
        db.session.commit()
        flash('Profile details updated successfully.', 'success')
        return redirect(url_for('auth.profile'))
    return render_template('profile.html', user=user)
