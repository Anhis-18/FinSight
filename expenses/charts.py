import plotly.express as px
from django.db import models
from django.db.models.functions import TruncMonth
from .models import Category



def Total_income_expense_bar_charts(qs):
    x_vals=['income','expense']
    Total_income=qs.filter(type='income').aggregate(total=models.Sum('amount'))['total']
    Total_expese=qs.filter(type='expense').aggregate(total=models.Sum('amount'))['total']
    y_vals=[Total_income,Total_expese]
    fig = px.bar(x=x_vals, y=y_vals)
    return fig

def category_pie_chart(qs):

    category_data = list(
        qs.values('category__name')
        .annotate(total=models.Sum('amount'))
        .order_by('-total')
    )

    categories = [
        item['category__name']
        for item in category_data
    ]

    amounts = [
        item['total']
        for item in category_data
    ]

    fig = px.pie(
        names=categories,
        values=amounts,
        hole=0.65,
        color_discrete_sequence=[
            '#4F46E5',
            '#818CF8',
            '#14B8A6',
            '#F59E0B',
            '#F43F5E',
            '#8B5CF6'
        ]
    )

    fig.update_traces(
        textinfo='percent',
        hovertemplate=(
            '%{label}<br>'
            'Amount: ₹%{value:,.2f}'
            '<br>Share: %{percent}'
            '<extra></extra>'
        )
    )

    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        font=dict(
            family='Inter, sans-serif',
            color='#64748B'
        ),
        margin=dict(t=20, b=50, l=20, r=20),
        height=350,
        legend=dict(
            orientation='h',
            x=0.5,
            xanchor='center',
            y=-0.1
        )
    )

    return fig

def monthly_financial_analysis(qs):

    monthly_data = (
        qs.annotate(month=TruncMonth('time'))
        .values('month')
        .annotate(
            income=models.Sum(
                'amount',
                filter=models.Q(type='income'),
                default=0
            ),
            expense=models.Sum(
                'amount',
                filter=models.Q(type='expense'),
                default=0
            )
        )
        .order_by('month')
    )

    results = []
    previous_month = None

    for item in monthly_data:

        current_month = item['month']

        if previous_month is not None:

            year = previous_month.year
            month = previous_month.month

            while True:
                month += 1

                if month > 12:
                    month = 1
                    year += 1

                if (year, month) >= (
                    current_month.year,
                    current_month.month
                ):
                    break

                missing_month = previous_month.replace(
                    year=year,
                    month=month,
                    day=1
                )

                results.append({
                    'month': missing_month.strftime('%b %Y'),
                    'income': None,
                    'expense': None,
                    'cash_flow': None,
                    'savings_rate': None,
                })

        previous_month = current_month

        income = item['income']
        expense = item['expense']

        results.append({
            'month': item['month'].strftime('%b %Y'),
            'income': income,
            'expense': expense,
            'cash_flow': income - expense,
            'savings_rate': (
                round((income - expense) / income * 100, 2)
                if income > 0 else None
            )
        })

    return results

def merchant_spending_analysis(qs, current_month):

    from datetime import timedelta

    current_start = current_month.replace(day=1)

    previous_start = (
        current_start - timedelta(days=1)
    ).replace(day=1)

    next_start = (
        current_start + timedelta(days=32)
    ).replace(day=1)

    merchant_data = (
        qs.filter(
            type='expense',
            time__gte=previous_start,
            time__lt=next_start
        )
        .exclude(merchant='')
        .annotate(
            merchant_name=models.functions.Lower(
                models.functions.Trim('merchant')
            )
        )
        .values('merchant_name')
        .annotate(
            current_total=models.Sum(
                'amount',
                filter=models.Q(time__gte=current_start),
                default=0
            ),
            previous_total=models.Sum(
                'amount',
                filter=models.Q(time__lt=current_start),
                default=0
            )
        )
        .order_by('-current_total', 'merchant_name')
    )

    results = []

    for item in merchant_data:

        current = item['current_total']
        previous = item['previous_total']

        if previous > 0:
            change = round(
                ((current - previous) / previous) * 100,
                2
            )
        else:
            change = None

        results.append({
            'merchant': item['merchant_name'],
            'current_total': current,
            'previous_total': previous,
            'change': change,
            'absolute_change': abs(change)
            if change is not None else None
        })

    return results


def monthly_spending_insight(qs, today):

    from datetime import timedelta

    current_start = today.replace(day=1)

    previous_end = current_start - timedelta(days=1)

    previous_start = previous_end.replace(day=1)

    completed_days = min(
        today.day - 1,
        previous_end.day
    )

    if completed_days == 0:
        return None

    current_cutoff = current_start + timedelta(
        days=completed_days
    )

    previous_cutoff = previous_start + timedelta(
        days=completed_days
    )

    expenses = qs.filter(type='expense')

    current_total = expenses.filter(
        time__gte=current_start,
        time__lt=current_cutoff
    ).aggregate(
        total=models.Sum('amount')
    )['total']

    previous_total = expenses.filter(
        time__gte=previous_start,
        time__lt=previous_cutoff
    ).aggregate(
        total=models.Sum('amount')
    )['total']

    if current_total is None or previous_total is None:
        return None

    if previous_total <= 0:
        return None

    difference = current_total - previous_total

    percentage = round(
        (difference / previous_total) * 100,
        2
    )

    if difference > 0:
        trend = 'increased'

    elif difference < 0:
        trend = 'decreased'

    else:
        trend = 'unchanged'

            # Category contribution analysis

    current_period = models.Q(
        time__gte=current_start,
        time__lt=current_cutoff
    )

    previous_period = models.Q(
        time__gte=previous_start,
        time__lt=previous_cutoff
    )

    category_data = (
        expenses.filter(current_period | previous_period)
        .values('category__name')
        .annotate(
            current=models.Sum(
                'amount',
                filter=current_period
            ),
            previous=models.Sum(
                'amount',
                filter=previous_period
            )
        )
        .order_by('category__name')
    )

    key_insight = None
    largest_change = 0

    for item in category_data:

        current_amount = item['current'] or 0
        previous_amount = item['previous'] or 0

        change = current_amount - previous_amount

        if difference == 0:
            break

        if change * difference <= 0:
            continue

        if abs(change) > largest_change:

            largest_change = abs(change)

            contribution = round(
                (largest_change / abs(difference)) * 100,
                2
            )

            key_insight = {
                'category': item['category__name'],
                'current': current_amount,
                'previous': previous_amount,
                'change': largest_change,
                'contribution': contribution,
                'has_previous': item['previous'] is not None,
                'has_current': item['current'] is not None,
            }

    return {
        'current_total': current_total,
        'previous_total': previous_total,
        'difference': abs(difference),
        'percentage': abs(percentage),
        'trend': trend,
        'key_insight': key_insight,
        'days': completed_days,
        'current_month': current_start.strftime('%B'),
        'previous_month': previous_start.strftime('%B'),
    }