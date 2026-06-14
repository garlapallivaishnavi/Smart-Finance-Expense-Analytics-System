from datetime import datetime
from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.models import SavingsGoal, db
from app.routes.utils import login_required, get_current_user

savings_bp = Blueprint('savings', __name__, url_prefix='/savings')


@savings_bp.route('/', methods=['GET', 'POST'])
@login_required
def savings_list():
    user = get_current_user()
    if request.method == 'POST':
        goal_name = request.form.get('goal_name', '').strip()
        target_amount = request.form.get('target_amount', '0').strip()
        current_amount = request.form.get('current_amount', '0').strip()
        deadline = request.form.get('deadline')
        try:
            target_amount = float(target_amount)
            current_amount = float(current_amount)
            deadline_date = datetime.strptime(deadline, '%Y-%m-%d').date()
            if not goal_name or target_amount <= 0 or current_amount < 0 or deadline_date < datetime.today().date():
                raise ValueError
            new_goal = SavingsGoal(user_id=user.user_id, goal_name=goal_name, target_amount=target_amount, current_amount=current_amount, deadline=deadline_date)
            db.session.add(new_goal)
            db.session.commit()
            flash('Savings goal created successfully.', 'success')
            return redirect(url_for('savings.savings_list'))
        except (TypeError, ValueError):
            flash('Complete the savings goal form with valid values.', 'warning')
    goals = SavingsGoal.query.filter_by(user_id=user.user_id).order_by(SavingsGoal.deadline).all()
    goal_items = []
    for goal in goals:
        progress = round((goal.current_amount / goal.target_amount) * 100, 0) if goal.target_amount else 0
        goal_items.append({
            'goal': goal,
            'progress': min(100, progress),
            'actual_progress': progress,
        })
    return render_template('savings.html', goals=goal_items)


@savings_bp.route('/edit/<int:goal_id>', methods=['GET', 'POST'])
@login_required
def edit_goal(goal_id):
    user = get_current_user()
    goal = SavingsGoal.query.filter_by(user_id=user.user_id, goal_id=goal_id).first_or_404()
    if request.method == 'POST':
        goal_name = request.form.get('goal_name', '').strip()
        target_amount = request.form.get('target_amount', '0').strip()
        current_amount = request.form.get('current_amount', '0').strip()
        deadline = request.form.get('deadline')
        try:
            target_amount = float(target_amount)
            current_amount = float(current_amount)
            deadline_date = datetime.strptime(deadline, '%Y-%m-%d').date()
            if not goal_name or target_amount <= 0 or current_amount < 0 or deadline_date < datetime.today().date():
                raise ValueError
            goal.goal_name = goal_name
            goal.target_amount = target_amount
            goal.current_amount = current_amount
            goal.deadline = deadline_date
            db.session.commit()
            flash('Savings goal updated successfully.', 'success')
            return redirect(url_for('savings.savings_list'))
        except (TypeError, ValueError):
            flash('Please provide valid savings goal details.', 'warning')
    return render_template('edit_savings.html', goal=goal)


@savings_bp.route('/delete/<int:goal_id>')
@login_required
def delete_goal(goal_id):
    user = get_current_user()
    goal = SavingsGoal.query.filter_by(user_id=user.user_id, goal_id=goal_id).first_or_404()
    db.session.delete(goal)
    db.session.commit()
    flash('Savings goal deleted.', 'info')
    return redirect(url_for('savings.savings_list'))
