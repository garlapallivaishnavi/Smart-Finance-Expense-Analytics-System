import csv
import io
from datetime import datetime
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from app.models import Income, Expense, Budget, SavingsGoal, Notification, db
from app.routes.utils import login_required, get_current_user

reports_bp = Blueprint('reports', __name__, url_prefix='/reports')


@reports_bp.route('/')
@login_required
def reports():
    user = get_current_user()
    incomes = Income.query.filter_by(user_id=user.user_id).order_by(Income.date.desc()).all()
    expenses = Expense.query.filter_by(user_id=user.user_id).order_by(Expense.date.desc()).all()
    budgets = Budget.query.filter_by(user_id=user.user_id).order_by(Budget.month.desc()).all()
    goals = SavingsGoal.query.filter_by(user_id=user.user_id).order_by(SavingsGoal.deadline).all()
    notifications = Notification.query.filter_by(user_id=user.user_id).order_by(Notification.created_at.desc()).limit(4).all()
    return render_template('reports.html', incomes=incomes, expenses=expenses, budgets=budgets, goals=goals, notifications=notifications)


def create_csv(records, headers):
    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(headers)
    for row in records:
        writer.writerow(row)
    buffer.seek(0)
    return buffer


@reports_bp.route('/export/csv')
@login_required
def export_csv():
    user = get_current_user()
    report_type = request.args.get('type', 'summary')
    if report_type == 'income':
        records = [(i.date, i.source, i.amount, i.notes or '') for i in Income.query.filter_by(user_id=user.user_id).order_by(Income.date.desc()).all()]
        headers = ['Date', 'Source', 'Amount', 'Notes']
        buffer = create_csv(records, headers)
        return send_file(io.BytesIO(buffer.getvalue().encode()), mimetype='text/csv', download_name='income_report.csv', as_attachment=True)
    if report_type == 'expense':
        records = [(e.date, e.category.category_name, e.amount, e.description) for e in Expense.query.filter_by(user_id=user.user_id).order_by(Expense.date.desc()).all()]
        headers = ['Date', 'Category', 'Amount', 'Description']
        buffer = create_csv(records, headers)
        return send_file(io.BytesIO(buffer.getvalue().encode()), mimetype='text/csv', download_name='expense_report.csv', as_attachment=True)
    if report_type == 'budget':
        records = [(b.month, b.category.category_name, b.budget_amount) for b in Budget.query.filter_by(user_id=user.user_id).order_by(Budget.month.desc()).all()]
        headers = ['Month', 'Category', 'Budget']
        buffer = create_csv(records, headers)
        return send_file(io.BytesIO(buffer.getvalue().encode()), mimetype='text/csv', download_name='budget_report.csv', as_attachment=True)
    if report_type == 'savings':
        records = [(g.goal_name, g.target_amount, g.current_amount, g.deadline) for g in SavingsGoal.query.filter_by(user_id=user.user_id).order_by(SavingsGoal.deadline).all()]
        headers = ['Goal', 'Target', 'Current', 'Deadline']
        buffer = create_csv(records, headers)
        return send_file(io.BytesIO(buffer.getvalue().encode()), mimetype='text/csv', download_name='savings_report.csv', as_attachment=True)
    flash('Invalid report selection.', 'warning')
    return redirect(url_for('reports.reports'))


@reports_bp.route('/export/pdf')
@login_required
def export_pdf():
    user = get_current_user()
    report_type = request.args.get('type', 'summary')
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter)
    styles = getSampleStyleSheet()
    elements = [Paragraph('FinSight AI Report', styles['Title']), Spacer(1, 12), Paragraph(f'Report Type: {report_type.title()}', styles['Heading2']), Spacer(1, 12)]

    if report_type == 'income':
        records = [('Date', 'Source', 'Amount', 'Notes')] + [(str(i.date), i.source, f'₹{i.amount:,.2f}', i.notes or '') for i in Income.query.filter_by(user_id=user.user_id).order_by(Income.date.desc()).all()]
    elif report_type == 'expense':
        records = [('Date', 'Category', 'Amount', 'Description')] + [(str(e.date), e.category.category_name, f'₹{e.amount:,.2f}', e.description) for e in Expense.query.filter_by(user_id=user.user_id).order_by(Expense.date.desc()).all()]
    elif report_type == 'budget':
        records = [('Month', 'Category', 'Budget')] + [(b.month, b.category.category_name, f'₹{b.budget_amount:,.2f}') for b in Budget.query.filter_by(user_id=user.user_id).order_by(Budget.month.desc()).all()]
    elif report_type == 'savings':
        records = [('Goal', 'Target', 'Current', 'Deadline')] + [(g.goal_name, f'₹{g.target_amount:,.2f}', f'₹{g.current_amount:,.2f}', str(g.deadline)) for g in SavingsGoal.query.filter_by(user_id=user.user_id).order_by(SavingsGoal.deadline).all()]
    else:
        records = [('Message',), ('No data available for this report type.',)]
    table = Table(records, hAlign='LEFT')
    elements.append(table)
    doc.build(elements)
    buffer.seek(0)
    return send_file(buffer, mimetype='application/pdf', download_name=f'{report_type}_report.pdf', as_attachment=True)
