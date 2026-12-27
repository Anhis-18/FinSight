import pytest
from django.test import Client
from django.urls import reverse
from expenses.models import User, Transaction, UpcomingPayment

pytestmark = pytest.mark.django_db


@pytest.fixture
def demo(settings):
    user = User.objects.create_user(username="FinSightDemo")
    settings.DEMO_USER_ID = str(user.pk)
    return user


def test_preview(client, demo):
    from expenses.factories import TransactionFactory
    TransactionFactory(user=demo)
    assert b"Try Live Demo" in client.get("/accounts/login/").content
    assert client.post("/demo/start/").status_code == 302
    assert "_auth_user_id" not in client.session
    for path in ["/", "/transactions/", "/charts/", "/get_transaction/?page=1",
                 "/transactions/?type=expense"]:
        response = client.get(path)
        assert response.status_code == 200
        assert response.wsgi_request.user == demo
        assert b"Add Transaction" not in response.content
        assert b"Edit transaction" not in response.content
        assert b"Schedule payment" not in response.content
    assert b"Exit demo" in client.get("/").content
    assert client.post("/demo/exit/").status_code == 302
    assert client.get("/transactions/").status_code == 302


def test_read_only(client, demo):
    client.post("/demo/start/")
    for url in ["Add_Transactions", "import", "export", "add_payment",
                "account_change_password", "account_email", "admin:index"]:
        for method in [client.get, client.post]:
            assert method(reverse(url)).status_code == 403
    for url in ["delete_transaction", "update_transaction", "edit_payment",
                "delete_payment", "mark_payment_paid"]:
        for method in [client.post, client.delete, client.get]:
            assert method(reverse(url, args=[1])).status_code == 403
    assert not Transaction.objects.filter(user=demo).exists()
    assert not UpcomingPayment.objects.filter(user=demo).exists()


def test_csrf_and_normal_user(demo, user, client):
    assert Client(enforce_csrf_checks=True).post("/demo/start/").status_code == 403
    assert client.get("/demo/start/").status_code == 405
    client.force_login(user)
    client.post("/demo/start/")
    assert client.get("/").wsgi_request.user == user
    assert b"Add Transaction" in client.get("/transactions/").content
    client.force_login(demo)
    assert client.post("/payments/add/").status_code == 403


def test_fail_closed(client, settings, demo):
    settings.DEMO_USER_ID = ""
    assert client.post("/demo/start/").status_code == 404
    assert b"Try Live Demo" not in client.get("/accounts/login/").content
    settings.DEMO_USER_ID = str(demo.pk)
    client.post("/demo/start/")
    demo.is_staff = True
    demo.save()
    assert client.get("/").status_code == 302
    assert client.post("/demo/start/").status_code == 404

