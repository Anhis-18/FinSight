import pytest

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from expenses.factories import UserFactory
from expenses.models import Transaction


pytestmark = pytest.mark.django_db


HEADER = "type,category,amount,time\n"
ROW = "expense,Food,150,2026-12-26\n"


# Helper function for CSV uploads
def upload(client, text):

    file = SimpleUploadedFile(
        "test.csv",
        text.encode(),
        "text/csv"
    )

    return client.post(
        reverse("import"),
        {"file": file}
    )


# Test valid CSV import
def test_valid_csv(client):

    user = UserFactory()

    client.force_login(user)

    response = upload(client, HEADER + ROW)

    assert response.status_code == 200

    item = Transaction.objects.get()

    assert item.user == user
    assert item.amount == 150


# Test invalid CSV records
@pytest.mark.parametrize(
    "bad_row",
    [
        "expense,Food,-50,2026-12-26",
        "expense,Unknown,50,2026-12-26",
        "income,Food,50,2026-12-26",
        "expense,Food,50,2026-02-30",
    ]
)
def test_reject_whole_file(client, bad_row):

    client.force_login(UserFactory())

    response = upload(
        client,
        HEADER + ROW + bad_row + "\n"
    )

    assert b"Invalid CSV" in response.content

    assert not Transaction.objects.exists()


# Test protection against unauthorized ownership
def test_reject_user_column(client):

    client.force_login(UserFactory())

    other = UserFactory()

    text = (
        "type,category,amount,time,user_id\n"
        f"expense,Food,150,2026-12-26,{other.pk}\n"
    )

    response = upload(client, text)

    assert b"Invalid CSV" in response.content

    assert not Transaction.objects.exists()