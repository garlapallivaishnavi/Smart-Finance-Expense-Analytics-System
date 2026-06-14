from datetime import date
from functools import wraps
from flask import session, redirect, url_for, flash
from app.models import User, Category, Expense, db


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please log in to continue.', 'warning')
            return redirect(url_for('auth.login'))
        return view(*args, **kwargs)
    return wrapped_view


def get_current_user():
    user_id = session.get('user_id')
    if not user_id:
        return None
    return User.query.filter_by(user_id=user_id).first()


DEFAULT_CATEGORIES = [
    'Food',
    'Rent',
    'Transport',
    'Travel',
    'Entertainment',
    'Health',
    'Utilities',
    'Subscription',
    'Shopping',
]


def ensure_default_categories():
    existing = {category.category_name for category in Category.query.all()}
    missing = [name for name in DEFAULT_CATEGORIES if name not in existing]
    if missing:
        db.session.add_all(Category(category_name=name) for name in missing)
        db.session.commit()


def month_bounds(month_key):
    year, month = [int(part) for part in month_key.split('-')]
    start = date(year, month, 1)
    if month == 12:
        end = date(year + 1, 1, 1)
    else:
        end = date(year, month + 1, 1)
    return start, end


def budget_status(usage, target):
    if target <= 0:
        return 'success'
    percent = (usage / target) * 100
    if percent >= 100:
        return 'danger'
    if percent >= 80:
        return 'warning'
    return 'success'


def budget_usage_for(user_id, category_id, month_key):
    start, end = month_bounds(month_key)
    usage = (
        db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0.0))
        .filter(
            Expense.user_id == user_id,
            Expense.category_id == category_id,
            Expense.date >= start,
            Expense.date < end,
        )
        .scalar()
    )
    return float(usage or 0.0)


def build_budget_item(budget):
    usage = budget_usage_for(budget.user_id, budget.category_id, budget.month)
    progress = round((usage / budget.budget_amount) * 100, 1) if budget.budget_amount else 0
    return {
        'budget': budget,
        'category': budget.category.category_name if budget.category else 'Uncategorized',
        'target': float(budget.budget_amount or 0),
        'usage': usage,
        'progress': min(100, progress),
        'actual_progress': progress,
        'status': budget_status(usage, budget.budget_amount or 0),
    }
