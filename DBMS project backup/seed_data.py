import os
from datetime import date, timedelta
from app import create_app
from app.models import db, User, Category, Income, Expense, Budget, SavingsGoal, Notification, FinancialScore

app = create_app()

with app.app_context():
    db.drop_all()
    db.create_all()

    demo = User(name="Aarav Mehta", email="demo@finsight.ai")
    demo.set_password("FinSight2026!")
    db.session.add(demo)

    categories = [
        Category(category_name="Food"),
        Category(category_name="Rent"),
        Category(category_name="Transport"),
        Category(category_name="Travel"),
        Category(category_name="Entertainment"),
        Category(category_name="Health"),
        Category(category_name="Utilities"),
        Category(category_name="Subscription"),
        Category(category_name="Shopping"),
    ]
    db.session.add_all(categories)
    db.session.commit()

    income_samples = [
        Income(user_id=demo.user_id, source="Salary", amount=145000, date=date.today().replace(day=1), notes="Monthly salary"),
        Income(user_id=demo.user_id, source="Consulting", amount=32000, date=date.today().replace(day=5), notes="Freelance advisory"),
        Income(user_id=demo.user_id, source="Investment Returns", amount=7800, date=date.today().replace(day=12), notes="Quarterly dividend"),
    ]
    db.session.add_all(income_samples)

    expense_samples = [
        Expense(user_id=demo.user_id, category_id=categories[0].category_id, amount=7200, description="Restaurant and groceries", date=date.today().replace(day=3)),
        Expense(user_id=demo.user_id, category_id=categories[1].category_id, amount=35000, description="Monthly rent", date=date.today().replace(day=1)),
        Expense(user_id=demo.user_id, category_id=categories[2].category_id, amount=5200, description="Uber and metro passes", date=date.today().replace(day=8)),
        Expense(user_id=demo.user_id, category_id=categories[3].category_id, amount=5400, description="Cinema and streaming night", date=date.today().replace(day=15)),
        Expense(user_id=demo.user_id, category_id=categories[4].category_id, amount=3200, description="Pharmacy and wellness", date=date.today().replace(day=18)),
        Expense(user_id=demo.user_id, category_id=categories[5].category_id, amount=4200, description="Electricity and mobile bill", date=date.today().replace(day=10)),
        Expense(user_id=demo.user_id, category_id=categories[6].category_id, amount=1800, description="Monthly subscriptions", date=date.today().replace(day=20)),
        Expense(user_id=demo.user_id, category_id=categories[7].category_id, amount=8900, description="Shopping and gadgets", date=date.today().replace(day=22)),
    ]
    db.session.add_all(expense_samples)

    budgets = [
        Budget(user_id=demo.user_id, category_id=categories[0].category_id, budget_amount=9500, month=date.today().strftime('%Y-%m')),
        Budget(user_id=demo.user_id, category_id=categories[1].category_id, budget_amount=36000, month=date.today().strftime('%Y-%m')),
        Budget(user_id=demo.user_id, category_id=categories[3].category_id, budget_amount=7000, month=date.today().strftime('%Y-%m')),
        Budget(user_id=demo.user_id, category_id=categories[7].category_id, budget_amount=12000, month=date.today().strftime('%Y-%m')),
    ]
    db.session.add_all(budgets)

    savings_goals = [
        SavingsGoal(user_id=demo.user_id, goal_name="Emergency Fund", target_amount=120000, current_amount=62000, deadline=date.today() + timedelta(days=300)),
        SavingsGoal(user_id=demo.user_id, goal_name="New Laptop", target_amount=150000, current_amount=40000, deadline=date.today() + timedelta(days=180)),
        SavingsGoal(user_id=demo.user_id, goal_name="Vacation Trip", target_amount=90000, current_amount=53000, deadline=date.today() + timedelta(days=220)),
    ]
    db.session.add_all(savings_goals)

    notifications = [
        Notification(user_id=demo.user_id, message="Great work! Your financial health improved this month.", status="success"),
        Notification(user_id=demo.user_id, message="Food spending is 18% higher than last month.", status="warning"),
        Notification(user_id=demo.user_id, message="You are close to reaching your Emergency Fund goal.", status="info"),
    ]
    db.session.add_all(notifications)

    score = FinancialScore(user_id=demo.user_id, score=78)
    db.session.add(score)

    db.session.commit()

    print("Seed data created successfully.")
