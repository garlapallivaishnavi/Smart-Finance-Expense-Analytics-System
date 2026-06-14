from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import Budget, Category, db
from app.routes.utils import build_budget_item, ensure_default_categories, login_required, get_current_user

budget_bp = Blueprint('budget', __name__, url_prefix='/budgets')


@budget_bp.route('/', methods=['GET', 'POST'])
@login_required
def budget_list():
    user = get_current_user()
    ensure_default_categories()
    categories = Category.query.order_by(Category.category_name).all()
    if request.method == 'POST':
        category_id = request.form.get('category')
        amount = request.form.get('amount', '0').strip()
        month = request.form.get('month')
        try:
            budget_amount = float(amount)
            if not category_id or budget_amount <= 0 or not month:
                raise ValueError
            existing_budget = Budget.query.filter_by(user_id=user.user_id, category_id=int(category_id), month=month).first()
            if existing_budget:
                existing_budget.budget_amount = budget_amount
                flash('Existing budget updated for that category and month.', 'success')
            else:
                new_budget = Budget(user_id=user.user_id, category_id=int(category_id), budget_amount=budget_amount, month=month)
                db.session.add(new_budget)
                flash('Budget plan created successfully.', 'success')
            db.session.commit()
            return redirect(url_for('budget.budget_list'))
        except (TypeError, ValueError):
            flash('Complete the budget entry with valid values.', 'warning')
    budgets = Budget.query.filter_by(user_id=user.user_id).order_by(Budget.month.desc()).all()
    budget_items = [build_budget_item(budget) for budget in budgets]
    return render_template('budgets.html', budgets=budget_items, categories=categories)


@budget_bp.route('/edit/<int:budget_id>', methods=['GET', 'POST'])
@login_required
def edit_budget(budget_id):
    user = get_current_user()
    budget = Budget.query.filter_by(user_id=user.user_id, budget_id=budget_id).first_or_404()
    ensure_default_categories()
    categories = Category.query.order_by(Category.category_name).all()
    if request.method == 'POST':
        category_id = request.form.get('category')
        amount = request.form.get('amount', '0').strip()
        month = request.form.get('month')
        try:
            budget_amount = float(amount)
            if not category_id or budget_amount <= 0 or not month:
                raise ValueError
            budget.category_id = int(category_id)
            budget.budget_amount = budget_amount
            budget.month = month
            db.session.commit()
            flash('Budget entry updated successfully.', 'success')
            return redirect(url_for('budget.budget_list'))
        except (TypeError, ValueError):
            flash('Invalid budget values.', 'warning')
    return render_template('edit_budget.html', budget=budget, categories=categories)


@budget_bp.route('/delete/<int:budget_id>')
@login_required
def delete_budget(budget_id):
    user = get_current_user()
    budget = Budget.query.filter_by(user_id=user.user_id, budget_id=budget_id).first_or_404()
    db.session.delete(budget)
    db.session.commit()
    flash('Budget plan deleted.', 'info')
    return redirect(url_for('budget.budget_list'))
