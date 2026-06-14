from collections import defaultdict
from datetime import datetime
from flask import Blueprint, render_template
from app.models import Income, Expense, Budget, SavingsGoal, Notification, FinancialScore, Category, db
from app.routes.utils import build_budget_item, login_required, get_current_user


dashboard_bp = Blueprint('dashboard', __name__)


def compute_financial_score(total_income, total_expenses, budgets, savings_goals):
    if total_income <= 0:
        return 0
    total_saved = sum(goal.get('current', 0) or 0 for goal in savings_goals)
    savings_rate = max(0, min(100, (total_saved / total_income) * 100))
    budget_discipline = 0
    if budgets:
        budget_scores = []
        for budget in budgets:
            if budget['target'] <= 0:
                budget_scores.append(100)
            else:
                budget_scores.append(max(0, 100 - max(0, ((budget['usage'] / budget['target']) * 100) - 80)))
        budget_discipline = sum(budget_scores) / len(budget_scores)
    goal_progress = 0
    if savings_goals:
        goal_progress = sum(min(1.0, g['progress']) for g in savings_goals) / len(savings_goals) * 100
    expense_ratio_score = max(0, min(100, 100 - ((total_expenses / total_income) * 100)))
    score = (savings_rate * 0.25) + (budget_discipline * 0.25) + (expense_ratio_score * 0.30) + (goal_progress * 0.20)
    return round(max(0, min(score, 100)), 0)


def health_status(score):
    if score < 40:
        return 'Poor'
    if score < 60:
        return 'Fair'
    if score < 80:
        return 'Good'
    return 'Excellent'


def build_insights(total_income, total_expenses, category_spend, budgets, savings_goals, score):
    insights = []
    if total_income > 0 and total_expenses > 0:
        ratio = total_expenses / total_income
        if ratio > 0.7:
            insights.append('Your expense-to-income ratio is high - focus on trimming discretionary spending.')
    if category_spend:
        top = max(category_spend, key=category_spend.get)
        insights.append(f'Spending on {top} is trending high this month. Consider a smarter budget for that category.')
    for budget in budgets:
        if budget['usage'] >= budget['target'] and budget['target'] > 0:
            insights.append(f'You exceeded the budget for {budget["category"]}. Review subscriptions or discretionary costs.')
        elif budget['usage'] >= budget['target'] * 0.8 and budget['target'] > 0:
            insights.append(f'You are nearing the limit for {budget["category"]} this month. Keep an eye on remaining expenses.')
    for goal in savings_goals:
        if goal['progress'] >= 1.0:
            insights.append(f'Congratulations! You achieved your {goal["goal_name"]} goal.')
        else:
            savings_needed = round(goal['target'] - goal['current'], 0)
            if savings_needed > 0:
                insights.append(f'You can reach {goal["goal_name"]} with ₹{savings_needed:,.0f} more saved.')
    if not insights and total_income <= 0 and total_expenses <= 0:
        insights.append('Add income, expenses, budgets, and savings goals to unlock personalized insights.')
    elif score >= 75:
        insights.append('Your financial health is strong. Keep building momentum with disciplined savings.')
    elif score >= 55:
        insights.append('Your finances are on the right track. Focus on consistent budgeting and saving.')
    else:
        insights.append('Start with a higher savings rate and better budget checks to improve your score.')
    return insights[:5]


@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def dashboard():
    user = get_current_user()
    incomes = Income.query.filter_by(user_id=user.user_id).order_by(Income.date.desc()).all()
    expenses = Expense.query.filter_by(user_id=user.user_id).order_by(Expense.date.desc()).all()
    goals_query = SavingsGoal.query.filter_by(user_id=user.user_id)
    goals_all = goals_query.order_by(SavingsGoal.deadline).all()
    notifications = Notification.query.filter_by(user_id=user.user_id).order_by(Notification.created_at.desc()).limit(5).all()
    categories = {c.category_id: c.category_name for c in Category.query.all()}

    total_income = float(
        db.session.query(db.func.coalesce(db.func.sum(Income.amount), 0.0))
        .filter(Income.user_id == user.user_id)
        .scalar() or 0.0
    )
    total_expenses = float(
        db.session.query(db.func.coalesce(db.func.sum(Expense.amount), 0.0))
        .filter(Expense.user_id == user.user_id)
        .scalar() or 0.0
    )
    total_savings = float(
        db.session.query(db.func.coalesce(db.func.sum(SavingsGoal.current_amount), 0.0))
        .filter(SavingsGoal.user_id == user.user_id)
        .scalar() or 0.0
    )
    net_balance = total_income - total_expenses - total_savings
    active_goals = sum(1 for g in goals_all if (g.current_amount or 0) < (g.target_amount or 0))

    monthly = defaultdict(lambda: {'income': 0.0, 'expense': 0.0})
    for income in incomes:
        monthly[income.date.strftime('%Y-%m')]['income'] += income.amount or 0
    for expense in expenses:
        monthly[expense.date.strftime('%Y-%m')]['expense'] += expense.amount or 0
    ordered_months = sorted(monthly.keys())[-6:]
    chart_months = [datetime.strptime(m, '%Y-%m').strftime('%b') for m in ordered_months]
    chart_income = [monthly[m]['income'] for m in ordered_months]
    chart_expense = [monthly[m]['expense'] for m in ordered_months]

    expense_trend = defaultdict(float)
    for expense in expenses:
        expense_trend[expense.date.strftime('%Y-%m')] += expense.amount or 0

    category_spend = defaultdict(float)
    for expense in expenses:
        category_spend[categories.get(expense.category_id, 'Other')] += expense.amount or 0

    budgets = []
    for budget in Budget.query.filter_by(user_id=user.user_id).all():
        item = build_budget_item(budget)
        budgets.append({
            'category': item['category'],
            'target': item['target'],
            'usage': item['usage'],
            'progress': item['progress'],
            'actual_progress': item['actual_progress'],
            'status': item['status'],
        })

    goals = []
    for goal in goals_all:
        progress = min(1.0, (goal.current_amount / goal.target_amount) if goal.target_amount else 0)
        goals.append({
            'goal_name': goal.goal_name,
            'current': goal.current_amount or 0,
            'target': goal.target_amount or 0,
            'progress': progress,
            'deadline': goal.deadline.strftime('%b %d, %Y'),
        })

    score = compute_financial_score(total_income, total_expenses, budgets, goals)
    status = health_status(score)
    insight_list = build_insights(total_income, total_expenses, category_spend, budgets, goals, score)

    existing_score = FinancialScore.query.filter_by(user_id=user.user_id).order_by(FinancialScore.calculated_at.desc()).first()
    if not existing_score or existing_score.score != score:
        new_score = FinancialScore(user_id=user.user_id, score=score)
        db.session.add(new_score)
        db.session.commit()

    return render_template(
        'dashboard.html',
        user=user,
        total_income=total_income,
        total_expenses=total_expenses,
        net_balance=net_balance,
        total_savings=total_savings,
        active_goals=active_goals,
        score=score,
        status=status,
        insights=insight_list,
        recent_incomes=incomes[:5],
        recent_expenses=expenses[:5],
        notifications=notifications,
        chart_months=chart_months,
        chart_income=chart_income,
        chart_expense=chart_expense,
        expense_trend=[
            (datetime.strptime(month, '%Y-%m').strftime('%b'), expense_trend[month])
            for month in sorted(expense_trend.keys())[-6:]
        ],
        category_spend=dict(category_spend),
        budgets=budgets,
        goals=goals,
    )
