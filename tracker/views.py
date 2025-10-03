from django.shortcuts import render, redirect, get_object_or_404
from .forms import IncomeForm, ExpenseForm
from .models import Income, Expense
from datetime import date, timedelta
from django.db.models import Sum, Min, Max
from django.utils.timezone import now
import calendar

def home(request):
    # Handle inline update/delete
    if request.method == 'POST':
        if 'income_id' in request.POST:
            income = get_object_or_404(Income, pk=request.POST['income_id'])
            if 'delete' in request.POST:
                income.delete()
            else:
                form = IncomeForm(request.POST, instance=income)
                if form.is_valid():
                    form.save()
        elif 'expense_id' in request.POST:
            expense = get_object_or_404(Expense, pk=request.POST['expense_id'])
            if 'delete' in request.POST:
                expense.delete()
            else:
                form = ExpenseForm(request.POST, instance=expense)
                if form.is_valid():
                    form.save()
        return redirect(request.get_full_path() or 'home')

    # Get filter from dropdown
    # Get filter and reference date from GET params
    filter_option = request.GET.get('filter', 'daily')
    ref_date_str = request.GET.get('current_date', None)
    today = date.today()

    # Convert ref_date_str to date object if exists
    if ref_date_str:
        ref_date = date.fromisoformat(ref_date_str)
    else:
        ref_date = today

    date_label = ""

    if filter_option == 'daily':
        incomes = Income.objects.filter(date=ref_date)
        expenses = Expense.objects.filter(date=ref_date)
        date_label = ref_date.strftime("%d %b %Y")
        prev_date = (ref_date - timedelta(days=1)).isoformat()
        next_date = (ref_date + timedelta(days=1)).isoformat()

    elif filter_option == 'weekly':
        start_of_week = ref_date - timedelta(days=ref_date.weekday())  # Monday
        end_of_week = start_of_week + timedelta(days=6)
        incomes = Income.objects.filter(date__range=[start_of_week, end_of_week])
        expenses = Expense.objects.filter(date__range=[start_of_week, end_of_week])
        date_label = f"{start_of_week.strftime('%d %b')} - {end_of_week.strftime('%d %b')}"
        prev_date = (start_of_week - timedelta(days=7)).isoformat()
        next_date = (start_of_week + timedelta(days=7)).isoformat()

    elif filter_option == 'monthly':
        start_of_month = ref_date.replace(day=1)
        last_day = calendar.monthrange(ref_date.year, ref_date.month)[1]
        end_of_month = ref_date.replace(day=last_day)
        incomes = Income.objects.filter(date__range=[start_of_month, end_of_month])
        expenses = Expense.objects.filter(date__range=[start_of_month, end_of_month])
        date_label = ref_date.strftime("%B %Y")
        # Move by one month (simple approach)
        prev_month = (start_of_month - timedelta(days=1)).replace(day=1)
        next_month = (end_of_month + timedelta(days=1)).replace(day=1)
        prev_date = prev_month.isoformat()
        next_date = next_month.isoformat()

    elif filter_option == 'yearly':
        start_of_year = ref_date.replace(month=1, day=1)
        end_of_year = ref_date.replace(month=12, day=31)
        incomes = Income.objects.filter(date__range=[start_of_year, end_of_year])
        expenses = Expense.objects.filter(date__range=[start_of_year, end_of_year])
        date_label = ref_date.strftime("%Y")
        prev_date = (start_of_year - timedelta(days=1)).replace(month=1, day=1).isoformat()
        next_date = (start_of_year + timedelta(days=365)).replace(month=1, day=1).isoformat()

    else:
        incomes = Income.objects.all()
        expenses = Expense.objects.all()
        date_label = "All Time"
        prev_date = next_date = None

    # Attach forms for inline edit/delete
    for income in incomes:
        income.form = IncomeForm(instance=income)
    for expense in expenses:
        expense.form = ExpenseForm(instance=expense)
        category = expense.category.lower()
        mapping = {
            'gym': 'expense-gym',
            'food': 'expense-food',
            'travel': 'expense-travel',
            'subscriptions': 'expense-subscriptions',
            'nightout': 'expense-nightout',
            'holiday': 'expense-holiday',
        }
        expense.row_class = mapping.get(category, '')

    total_income = sum(income.amount for income in incomes)
    total_expenses = sum(expense.amount for expense in expenses)
    balance = total_income - total_expenses

    return render(request, 'tracker/home.html', {
        'incomes': incomes,
        'expenses': expenses,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'filter_option': filter_option,
        'date_label': date_label,
        'prev_date': prev_date,
        'next_date': next_date,
    })

def add_income(request):
    if request.method == 'POST':
        form = IncomeForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = IncomeForm()
    return render(request, 'tracker/add_income.html', {'form': form})

def add_expense(request):
    if request.method == 'POST':
        form = ExpenseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('home')
    else:
        form = ExpenseForm()
    return render(request, 'tracker/add_expense.html', {'form': form})


def spending(request):
    filter_type = request.GET.get('filter', 'day')
    current_date_str = request.GET.get('current_date')
    if current_date_str:
        current_date = date.fromisoformat(current_date_str)
    else:
        current_date = date.today()

    # Determine start and end dates based on filter
    if filter_type == 'day':
        start_date = end_date = current_date
    elif filter_type == 'week':
        start_date = current_date - timedelta(days=current_date.weekday())  # Monday
        end_date = start_date + timedelta(days=6)
    elif filter_type == 'month':
        start_date = current_date.replace(day=1)
        last_day = calendar.monthrange(current_date.year, current_date.month)[1]
        end_date = current_date.replace(day=last_day)
    elif filter_type == 'year':
        start_date = current_date.replace(month=1, day=1)
        end_date = current_date.replace(month=12, day=31)
    else:
        start_date = end_date = current_date

    # Get transactions in the selected period
    incomes = Income.objects.filter(date__range=[start_date, end_date])
    expenses = Expense.objects.filter(date__range=[start_date, end_date])

    total_income = incomes.aggregate(total=Sum('amount'))['total'] or 0
    total_expenses = expenses.aggregate(total=Sum('amount'))['total'] or 0
    balance = total_income - total_expenses

    # Category-wise expense totals (only show categories with actual expenses)
    category_totals = []
    for cat_value, cat_name in Expense.CATEGORY_CHOICES:
        cat_total = expenses.filter(category=cat_value).aggregate(total=Sum('amount'))['total'] or 0
        if cat_total > 0:
            category_totals.append({'category': cat_name, 'total': cat_total})

    # Previous / Next date navigation (no limits)
    if filter_type == 'day':
        prev_date = (start_date - timedelta(days=1)).isoformat()
        next_date = (start_date + timedelta(days=1)).isoformat()
    elif filter_type == 'week':
        prev_date = (start_date - timedelta(days=7)).isoformat()
        next_date = (start_date + timedelta(days=7)).isoformat()
    elif filter_type == 'month':
        prev_month = (start_date.replace(day=1) - timedelta(days=1)).replace(day=1)
        next_month = (start_date.replace(day=28) + timedelta(days=4)).replace(day=1)
        prev_date = prev_month.isoformat()
        next_date = next_month.isoformat()
    elif filter_type == 'year':
        prev_date = start_date.replace(year=start_date.year-1).isoformat()
        next_date = start_date.replace(year=start_date.year+1).isoformat()

    # Label to display
    if filter_type == 'day':
        date_label = start_date.strftime('%d %b %Y')
    elif filter_type == 'week':
        date_label = f"{start_date.strftime('%d %b')} - {end_date.strftime('%d %b')}"
    elif filter_type == 'month':
        date_label = start_date.strftime('%B %Y')
    elif filter_type == 'year':
        date_label = start_date.strftime('%Y')

    context = {
        'filter_type': filter_type,
        'current_date': current_date.isoformat(),
        'prev_date': prev_date,
        'next_date': next_date,
        'date_label': date_label,
        'total_income': total_income,
        'total_expenses': total_expenses,
        'balance': balance,
        'category_totals': category_totals,
    }

    return render(request, 'tracker/spending.html', context)
