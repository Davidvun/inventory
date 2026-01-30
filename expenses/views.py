from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Expense, ExpenseCategory

@login_required
def expenses_list(request):
    expenses = Expense.objects.filter(business=request.user.business).order_by('-expense_date')
    return render(request, 'expenses/expenses_list.html', {'expenses': expenses})

@login_required
def add_expense(request):
    if request.method == 'POST':
        Expense.objects.create(
            business=request.user.business,
            title=request.POST.get('title'),
            amount=request.POST.get('amount'),
            expense_date=request.POST.get('expense_date'),
            payment_method=request.POST.get('payment_method'),
            created_by=request.user
        )
        messages.success(request, 'Expense added successfully!')
        return redirect('expenses_list')
    
    categories = ExpenseCategory.objects.filter(business=request.user.business)
    return render(request, 'expenses/add_expense.html', {'categories': categories})
