from django.shortcuts import render,redirect,get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.views.decorators.http import require_http_methods
from expenses.filters import TransactionFilter
from expenses.forms import TransactionForm, UpcomingPaymentForm
from expenses.models import Transaction, Category, UpcomingPayment
from .charts import (
    Total_income_expense_bar_charts,
    category_pie_chart,
    monthly_financial_analysis,
    merchant_spending_analysis,
    monthly_spending_insight
)
from django.http import HttpResponse
from expenses.resources import TransactionResource
import csv
import io
from django.db import transaction as db_transaction
from django.urls import reverse
from django.conf import settings
from django.core.paginator import Paginator
from django.db.models import Sum
from django.db.models.functions import TruncMonth
from django.utils import timezone
from datetime import date
from calendar import monthrange


# Create your views here.
def home(request):
    if not request.user.is_authenticated:
        return render(request, 'expenses/home.html')

    transactions = Transaction.objects.filter(
        user=request.user
    ).select_related('category')

    total_income = transactions.Total_income()
    total_expense = transactions.Total_expense()
    net_savings = total_income - total_expense

    savings_rate = (
        round((net_savings / total_income) * 100, 2)
        if total_income > 0 else 0
    )

    expense_breakdown = list(
        transactions.filter(type='expense')
        .values('category__name')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    highest_expense = (
        expense_breakdown[0]
        if expense_breakdown else None
    )
        # Monthly financial trends
    today = timezone.localdate()
        # Upcoming Payments
    upcoming_payments = list(
        UpcomingPayment.objects.filter(
            user=request.user,
            paid_at__isnull=True
        ).select_related('category')
        .order_by('due_date', 'id')
    )

    for payment in upcoming_payments:

        payment.days_remaining = (
            payment.due_date - today
        ).days

        if payment.days_remaining < 0:
            payment.status = 'Overdue'

        elif payment.days_remaining == 0:
            payment.status = 'Due Today'

        elif payment.days_remaining <= 3:
            payment.status = 'Due Soon'

        else:
            payment.status = 'Upcoming'

    upcoming_total = sum(
        payment.amount for payment in upcoming_payments
    )


        # Completed Payment History
    paid_payments = UpcomingPayment.objects.filter(
        user=request.user,
        paid_at__isnull=False
    ).select_related(
        'category',
        'transaction'
    ).order_by('-paid_at', '-pk')

    paid_count = paid_payments.count()

    paid_total = paid_payments.aggregate(
        total=Sum('amount')
    )['total'] or 0

    monthly_labels = []
    monthly_income = []
    monthly_expense = []

    for offset in range(5, -1, -1):
        month_index = today.year * 12 + today.month - 1 - offset

        year, month = divmod(month_index, 12)
        month += 1

        month_start = date(year, month, 1)

        month_transactions = transactions.filter(
            time__year=year,
            time__month=month
        )

        monthly_labels.append(
            month_start.strftime('%b %Y')
        )

        monthly_income.append(
            float(month_transactions.Total_income())
        )

        monthly_expense.append(
            float(month_transactions.Total_expense())
        )

    context = {
        'total_income': total_income,
        'total_expense': total_expense,
        'net_savings': net_savings,
        'savings_rate': savings_rate,
        'transaction_count': transactions.count(),
        'recent_transactions': transactions.order_by('-time', '-id')[:8],
        'upcoming_payments': upcoming_payments,
        'upcoming_total': upcoming_total,
        'upcoming_count': len(upcoming_payments),
        
        'paid_payments': paid_payments,
        'paid_count': paid_count,
        'paid_total': paid_total,
        
        'expense_breakdown': expense_breakdown,
        'highest_expense': highest_expense,
        'monthly_labels': monthly_labels,
        'monthly_income': monthly_income,
        'monthly_expense': monthly_expense,
    }

    return render(request, 'expenses/home.html', context)

@login_required
def Transactions(request):
    transaction=Transaction.objects.filter(user=request.user).select_related('category')
    transacion_filter=TransactionFilter(
        request.GET,
        queryset=transaction,
    )
    paginator=Paginator(transacion_filter.qs,settings.PAGE_SIZE)
    transaction_page = paginator.page(1)
    Totale_Income=transacion_filter.qs.Total_income()
    Totale_Expense=transacion_filter.qs.Total_expense()
    context={ 'transactions':transaction_page,
             'filter':transacion_filter,
             'Totale_Income':Totale_Income,
              'Totale_Expense':Totale_Expense,
              'Net_income':Totale_Income-Totale_Expense,
             
             }
    if request.htmx:
        return render(request, 'partials/Transactions_container.html',context)
        
    return render(request, 'expenses/Transactions.html',context)
@login_required
def get_transaction(request):
    transaction=Transaction.objects.filter(user=request.user).select_related('category')
    transacion_filter=TransactionFilter(
        request.GET,
        queryset=transaction,
    )
    paginator=Paginator(transacion_filter.qs,settings.PAGE_SIZE)
    page_number = request.GET.get("page") or 1
    transactions = paginator.get_page(page_number)
    context = {
        'transactions': transactions,
    }
    return render(
        request,
        'partials/Transactions_container.html#transaction_list',
        context
    )


@login_required
def Add_Transaction(request):
    form = TransactionForm()
    if request.method == 'POST':
        form = TransactionForm(request.POST)
        if  form.is_valid():     
            transaction = form.save(commit=False)
            transaction.user = request.user  
            transaction.save()
            return render(request,'partials/success_transaction.html',{'message':'transaction has been added successfuly'})  

    return render(request, 'partials/add_transaction.html' , {'form': form})


@login_required
def update_transaction(request, pk):

    transaction = get_object_or_404(
        Transaction,
        pk=pk,
        user=request.user
    )

    if request.method == 'POST':

        form = TransactionForm(
            request.POST,
            instance=transaction
        )

        if form.is_valid():

            form.save()

            return render(
                request,
                'partials/success_transaction.html',
                {
                    'message': 'Transaction updated successfully.'
                }
            )

    else:

        form = TransactionForm(instance=transaction)

    context = {
        'form': form,
        'transaction': transaction
    }

    return render(
        request,
        'partials/update_transaction.html',
        context
    )


@require_http_methods('DELETE')
@login_required
def delete_transaction(request,pk):
    transaction=get_object_or_404(Transaction,pk=pk,user=request.user)
    transaction.delete()
    
    return render(request,'partials/success_transaction.html',{'message':f'transaction of {transaction.amount } in {transaction.time} is successefuly deleted '})
                   

@login_required
def Charts(request):
    transactions = Transaction.objects.filter(user=request.user)
    filters = TransactionFilter(request.GET, queryset=transactions)
    selected = filters.qs

    income = selected.Total_income()
    expenses = selected.Total_expense()
    net = income - expenses

    def by_category(kind):
        return list(
            selected.filter(type=kind)
            .values('category__name')
            .annotate(total=Sum('amount'))
            .order_by('-total', 'category__name')
        )

    context = {
        'filter': filters,
        'total_income': income,
        'total_expense': expenses,
        'net_cash_flow': net,
        'savings_rate': round(net / income * 100, 2)
        if income > 0 else None,
        'transaction_count': selected.count(),
        'monthly_analysis': monthly_financial_analysis(selected),
            'spending_insight': monthly_spending_insight(
                transactions,
                timezone.localdate()
        ),
        'merchant_analysis': merchant_spending_analysis(
            transactions, timezone.localdate()
        ),
        'expense_rows': by_category('expense'),
        'income_rows': by_category('income'),
    }

    template = (
        'partials/Charts_container.html'
        if request.htmx else 'expenses/Charts.html'
    )

    return render(request, template, context)
    

@login_required
def export(request):
    if request.htmx:
        return HttpResponse(headers={'Hx-redirect':request.get_full_path()})
    transaction=Transaction.objects.filter(user=request.user).select_related('category')
    transacion_filter=TransactionFilter(    
        request.GET,
        queryset=transaction,
    )
    data=TransactionResource().export(transacion_filter.qs)
    response=HttpResponse(data.csv)
    response['Content-Disposition'] = 'attachment; filename="transactions.csv"'
    return response

                
@login_required
def import_transaction(request):
    if request.method != 'POST':
        return render(request, 'partials/import.html')
    upload = request.FILES.get('file')
    def error():
        return render(
            request,
            'partials/error_transaction.html',
            {
                'message': 'Invalid CSV. No transactions were imported.'
            }
        )
    if upload is None or upload.size > 2 * 1024 * 1024:
        return error()
    try:
        raw = upload.read().decode('utf-8-sig')
        dialect = csv.Sniffer().sniff(raw[:4096], delimiters=',;')
        reader = csv.DictReader(io.StringIO(raw), dialect=dialect)
        required_columns = {'type', 'category', 'amount', 'time'}
        optional_columns = {'merchant'}

        columns = reader.fieldnames or []

        if len(columns) != len(set(columns)):
            return error()

        if not required_columns.issubset(columns):
            return error()

        if not set(columns).issubset(required_columns | optional_columns):
            return error()
        records = []
        for row in reader:
            if len(records) >= 5000 or None in row:
                return error()
            category = Category.objects.get(name=row['category'])
            form = TransactionForm({**row, 'category': category.pk})
            if not form.is_valid():
                return error()
            record = form.save(commit=False)
            record.user = request.user
            records.append(record)
        if not records:
            return error()
    except (UnicodeError, csv.Error, Category.DoesNotExist, Category.MultipleObjectsReturned, TypeError, ValueError):
        return error()
    with db_transaction.atomic():
        Transaction.objects.bulk_create(records)
    return render(request, 'partials/success_transaction.html',
                  {'message': f'{len(records)} transactions were uploaded successfully'})


# Upcoming Payments

@login_required
@require_http_methods(["GET", "POST"])
def payment_form(request, pk=None):

    payment = None

    if pk is not None:
        payment = get_object_or_404(
            UpcomingPayment,
            pk=pk,
            user=request.user,
            paid_at__isnull=True
        )

    if request.method == "POST":
        form = UpcomingPaymentForm(
            request.POST,
            instance=payment
        )

        if form.is_valid():
            payment = form.save(commit=False)
            payment.user = request.user
            payment.save()

            return redirect('home')

    else:
        form = UpcomingPaymentForm(
            instance=payment
        )

    context = {
        'form': form,
        'payment': payment,
    }

    return render(
        request,
        'expenses/payment_form.html',
        context
    )


def get_next_due_date(due_date, frequency):

    year = due_date.year
    month = due_date.month
    day = due_date.day

    if frequency == 'monthly':
        month += 1

        if month > 12:
            month = 1
            year += 1

    elif frequency == 'yearly':
        year += 1

    else:
        return None

    last_day = monthrange(year, month)[1]

    return date(year, month, min(day, last_day))


@login_required
@require_http_methods(["POST"])
def mark_payment_paid(request, pk):

    with db_transaction.atomic():

        paid_time = timezone.now()

        updated = UpcomingPayment.objects.filter(
            pk=pk,
            user=request.user,
            paid_at__isnull=True
        ).update(paid_at=paid_time)

        if not updated:
            return redirect('home')

        payment = get_object_or_404(
            UpcomingPayment,
            pk=pk,
            user=request.user
        )

        expense = Transaction.objects.create(
            user=request.user,
            category=payment.category,
            merchant=payment.merchant,
            type='expense',
            amount=payment.amount,
            time=timezone.localdate(paid_time)
        )

        payment.transaction = expense
        payment.save(update_fields=['transaction'])

        next_due = get_next_due_date(
            payment.due_date,
            payment.frequency
        )

        if next_due:
            UpcomingPayment.objects.create(
                user=request.user,
                title=payment.title,
                merchant=payment.merchant,
                category=payment.category,
                amount=payment.amount,
                due_date=next_due,
                frequency=payment.frequency
            )

    notification = (
        f"{payment.title} — ₹{payment.amount:,.2f} "
        f"recorded successfully."
    )

    if next_due:
        notification += (
            f" Next payment scheduled for "
            f"{next_due.strftime('%d %B %Y')}."
        )

    messages.success(
        request,
        notification,
        extra_tags='payment'
    )

    return redirect('home')


@login_required
@require_http_methods(["POST"])
def delete_payment(request, pk):

    payment = get_object_or_404(
        UpcomingPayment,
        pk=pk,
        user=request.user,
        paid_at__isnull=True
    )

    payment.delete()

    return redirect('home')
