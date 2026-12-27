from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from expenses.models import User, Transaction, UpcomingPayment


class Command(BaseCommand):
    help = "Enable the public preview only for the original fictional dataset."

    def handle(self, **options):
        user = User.objects.filter(username="FinSightDemo", is_active=True,
                                   is_staff=False, is_superuser=False, email="").first()
        if not user:
            raise CommandError("No eligible FinSightDemo account. No changes made.")
        rows = Transaction.objects.filter(user=user)
        bills = UpcomingPayment.objects.filter(user=user)
        if (rows.count(), rows.Total_income(), rows.Total_expense(),
                bills.count()) != (110, 350700, 235123, 8):
            raise CommandError("Demo totals differ. Review the account before enabling.")
        path = settings.BASE_DIR / ".demo-user-id"
        if path.exists() and path.read_text().strip() != str(user.pk):
            raise CommandError("Another demo ID is configured.")
        path.write_text(str(user.pk))
        self.stdout.write("FinSightDemo configured. Reload the web app.")
