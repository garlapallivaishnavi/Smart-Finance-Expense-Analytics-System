from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import Income, db
from app.routes.utils import login_required, get_current_user

income_bp = Blueprint('income', __name__, url_prefix='/income')


@income_bp.route('/', methods=['GET', 'POST'])
@login_required
def income_list():
    user = get_current_user()
    if request.method == 'POST':
        source = request.form.get('source', '').strip()
        amount = request.form.get('amount', '0').strip()
        date_value = request.form.get('date')
        notes = request.form.get('notes', '').strip()
        try:
            amount = float(amount)
            date_obj = datetime.strptime(date_value, '%Y-%m-%d').date()
            if not source or amount <= 0:
                raise ValueError
            new_income = Income(user_id=user.user_id, source=source, amount=amount, date=date_obj, notes=notes)
            db.session.add(new_income)
            db.session.commit()
            flash('Income record added successfully.', 'success')
            return redirect(url_for('income.income_list'))
        except (TypeError, ValueError):
            flash('Enter a valid source, amount, and date.', 'warning')
    incomes = Income.query.filter_by(user_id=user.user_id).order_by(Income.date.desc()).all()
    return render_template('income.html', incomes=incomes)


@income_bp.route('/edit/<int:income_id>', methods=['GET', 'POST'])
@login_required
def edit_income(income_id):
    user = get_current_user()
    income = Income.query.filter_by(user_id=user.user_id, income_id=income_id).first_or_404()
    if request.method == 'POST':
        source = request.form.get('source', '').strip()
        amount = request.form.get('amount', '0').strip()
        date_value = request.form.get('date')
        notes = request.form.get('notes', '').strip()
        try:
            amount = float(amount)
            date_obj = datetime.strptime(date_value, '%Y-%m-%d').date()
            if not source or amount <= 0:
                raise ValueError
            income.source = source
            income.amount = amount
            income.date = date_obj
            income.notes = notes
            db.session.commit()
            flash('Income entry updated.', 'success')
            return redirect(url_for('income.income_list'))
        except (TypeError, ValueError):
            flash('Enter valid income details.', 'warning')
    return render_template('edit_income.html', income=income)


@income_bp.route('/delete/<int:income_id>')
@login_required
def delete_income(income_id):
    user = get_current_user()
    income = Income.query.filter_by(user_id=user.user_id, income_id=income_id).first_or_404()
    db.session.delete(income)
    db.session.commit()
    flash('Income entry removed.', 'info')
    return redirect(url_for('income.income_list'))
