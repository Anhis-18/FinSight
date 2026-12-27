import pytest
from datetime import date
from django.urls import reverse

from expenses.models import (
    Category,
    Transaction,
    UpcomingPayment
)

from expenses.factories import UserFactory


pytestmark = pytest.mark.django_db


# Create a temporary payment for testing
@pytest.fixture
def bill(client, user):

    client.force_login(user)

    return UpcomingPayment.objects.create(
        user=user,
        title="Spotify Premium",
        merchant="Spotify",
        category=Category.objects.get(
            name="Subscriptions"
        ),
        amount=119,
        due_date=date(2027, 1, 5),
        frequency="monthly"
    )


# Test 1: Scheduling should not create an expense
def test_schedule(client, user):

    client.force_login(user)

    response = client.post(
        reverse("add_payment"),
        {
            "title": "Spotify Premium",
            "merchant": "Spotify",
            "category": Category.objects.get(
                name="Subscriptions"
            ).pk,
            "amount": "119",
            "due_date": "2027-01-05",
            "frequency": "monthly"
        }
    )

    assert response.status_code == 302

    assert UpcomingPayment.objects.get(
        user=user
    ).paid_at is None

    assert not Transaction.objects.exists()


# Test 2: Payment, recurrence and duplicate prevention
def test_pay_once(client, bill):

    url = reverse(
        "mark_payment_paid",
        args=[bill.pk]
    )

    for _ in range(2):
        assert client.post(url).status_code == 302

    bill.refresh_from_db()

    assert bill.paid_at is not None

    expense = Transaction.objects.get()

    assert expense == bill.transaction
    assert expense.type == "expense"
    assert expense.amount == 119
    assert expense.user == bill.user

    next_bill = UpcomingPayment.objects.get(
        paid_at=None
    )

    assert next_bill.due_date == date(2027, 2, 5)


# Test 3: Prevent unauthorized payment access
def test_other_user(client, bill):

    client.force_login(UserFactory())

    client.post(
        reverse(
            "mark_payment_paid",
            args=[bill.pk]
        )
    )

    bill.refresh_from_db()

    assert bill.paid_at is None

    assert not Transaction.objects.exists()


# Test 4: Recurring payment edge cases
@pytest.mark.parametrize(
    "frequency, due, expected",
    [
        ("once", date(2027, 1, 5), None),

        ("monthly",
         date(2027, 1, 31),
         date(2027, 2, 28)),

        ("monthly",
         date(2026, 12, 15),
         date(2027, 1, 15)),

        ("yearly",
         date(2027, 3, 10),
         date(2028, 3, 10)),

        ("yearly",
         date(2028, 2, 29),
         date(2029, 2, 28)),
    ]
)
def test_next_payment(client, bill, frequency, due, expected):

    bill.frequency = frequency
    bill.due_date = due
    bill.save()

    response = client.post(
        reverse(
            "mark_payment_paid",
            args=[bill.pk]
        )
    )

    assert response.status_code == 302

    bill.refresh_from_db()

    assert bill.paid_at is not None
    assert Transaction.objects.count() == 1

    pending = UpcomingPayment.objects.filter(
        user=bill.user,
        paid_at=None
    )

    if expected is None:

        assert not pending.exists()

    else:

        renewal = pending.get()

        assert renewal.due_date == expected
        assert renewal.frequency == frequency
        assert renewal.amount == bill.amount    