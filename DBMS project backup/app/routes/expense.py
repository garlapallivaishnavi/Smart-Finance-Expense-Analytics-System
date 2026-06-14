from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import Expense, Category, db
from app.routes.utils import ensure_default_categories, login_required, get_current_user

expense_bp = Blueprint('expense', __name__, url_prefix='/expenses')


@expense_bp.route('/', methods=['GET', 'POST'])
@login_required
def expense_list():
    user = get_current_user()
    ensure_default_categories()
    categories = Category.query.order_by(Category.category_name).all()
    query = Expense.query.filter_by(user_id=user.user_id)
    search = request.args.get('search', '').strip()
    category_id = request.args.get('category')
    date_filter = request.args.get('date')
    if search:
        query = query.filter(Expense.description.ilike(f'%{search}%'))
    if category_id and category_id.isdigit():
        query = query.filter_by(category_id=int(category_id))
    if date_filter:
        try:
            query = query.filter(Expense.date == datetime.strptime(date_filter, '%Y-%m-%d').date())
        except ValueError:
            flash('Ignoring invalid date filter.', 'warning')
    expenses = query.order_by(Expense.date.desc()).all()
    if request.method == 'POST':
        category_id = request.form.get('category')
        amount = request.form.get('amount', '0').strip()
        description = request.form.get('description', '').strip()
        date_value = request.form.get('date')
        try:
            amount = float(amount)
            date_obj = datetime.strptime(date_value, '%Y-%m-%d').date()
            if not description or amount <= 0 or not category_id:
                raise ValueError
            new_expense = Expense(user_id=user.user_id, category_id=int(category_id), amount=amount, description=description, date=date_obj)
            db.session.add(new_expense)
            db.session.commit()
            flash('Expense saved successfully.', 'success')
            return redirect(url_for('expense.expense_list'))
        except (TypeError, ValueError):
            flash('Complete the expense form with a valid amount and date.', 'warning')
    return render_template('expenses.html', expenses=expenses, categories=categories)


@expense_bp.route('/edit/<int:expense_id>', methods=['GET', 'POST'])
@login_required
def edit_expense(expense_id):
    user = get_current_user()
    expense = Expense.query.filter_by(user_id=user.user_id, expense_id=expense_id).first_or_404()
    ensure_default_categories()
    categories = Category.query.order_by(Category.category_name).all()
    if request.method == 'POST':
        category_id = request.form.get('category')
        amount = request.form.get('amount', '0').strip()
        description = request.form.get('description', '').strip()
        date_value = request.form.get('date')
        try:
            amount = float(amount)
            date_obj = datetime.strptime(date_value, '%Y-%m-%d').date()
            if not description or amount <= 0 or not category_id:
                raise ValueError
            expense.category_id = int(category_id)
            expense.amount = amount
            expense.description = description
            expense.date = date_obj
            db.session.commit()
            flash('Expense entry updated.', 'success')
            return redirect(url_for('expense.expense_list'))
        except (TypeError, ValueError):
            flash('Fix the form values and try again.', 'warning')
    return render_template('edit_expense.html', expense=expense, categories=categories)


@expense_bp.route('/delete/<int:expense_id>')
@login_required
def delete_expense(expense_id):
    user = get_current_user()
    expense = Expense.query.filter_by(user_id=user.user_id, expense_id=expense_id).first_or_404()
    db.session.delete(expense)
    db.session.commit()
    flash('Expense removed successfully.', 'info')
    return redirect(url_for('expense.expense_list'))
