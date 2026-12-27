from datetime import date
import pytest

from expenses.forms import (
    TransactionForm,
    UpcomingPaymentForm
)

from expenses.models import Category, Transaction
from expenses.factories import UserFactory
from expenses.charts import monthly_spending_insight


pytestmark = pytest.mark.django_db


# Test category validation
@pytest.mark.parametrize(
    "kind, name, valid",
    [
        ("income", "Salary", True),
        ("expense", "Food", True),
        ("income", "Food", False),
        ("expense", "Salary", False),
    ]
)
def test_category_match(kind, name, valid):

    form = TransactionForm({
        "type": kind,
        "category": Category.objects.get(name=name).pk,
        "amount": "100",
        "time": "2027-01-01",
    })

    assert form.is_valid() == valid

    if not valid:
        assert "category" in form.errors


# Test expense-only payment categories
def test_payment_categories():

    choices = UpcomingPaymentForm().fields[
        "category"
    ].queryset

    assert choices.filter(
        name="Subscriptions"
    ).exists()

    assert not choices.exclude(
        category_type="expense"
    ).exists()


# Test monthly financial insights
def test_monthly_comparison():

    user = UserFactory()

    for day, name, amount in [
        ("2026-12-01", "Food", 100),
        ("2026-12-03", "Food", 900),
        ("2027-01-01", "Food", 120),
        ("2027-01-02", "Rent", 80),
        ("2027-01-03", "Food", 500),
    ]:

        Transaction.objects.create(
            user=user,
            type="expense",
            time=day,
            category=Category.objects.get(name=name),
            amount=amount
        )

    qs = Transaction.objects.filter(user=user)

    result = monthly_spending_insight(
        qs,
        date(2027, 1, 3)
    )

    assert result["days"] == 2
    assert result["previous_total"] == 100
    assert result["current_total"] == 200
    assert result["percentage"] == 100
    assert result["trend"] == "increased"

    key = result["key_insight"]

    assert key["category"] == "Rent"
    assert key["contribution"] == 80
    assert not key["has_previous"]

    assert monthly_spending_insight(
        qs,
        date(2027, 1, 1)
    ) is None