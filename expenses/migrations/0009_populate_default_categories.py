from django.db import migrations


def populate_categories(apps, schema_editor):

    Category = apps.get_model('expenses', 'Category')
    db_alias = schema_editor.connection.alias

    # Income Categories
    income_categories = {
        'Salary': 'fa-solid fa-money-check-dollar',
        'Freelancing': 'fa-solid fa-laptop-code',
        'Business': 'fa-solid fa-briefcase',
        'Interest': 'fa-solid fa-building-columns',
        'Dividends': 'fa-solid fa-chart-line',
        'Bonus': 'fa-solid fa-award',
        'Gifts': 'fa-solid fa-gift',
        'Other Income': 'fa-solid fa-wallet',
    }

    # Expense Categories
    expense_categories = {
        'Food': 'fa-solid fa-utensils',
        'Groceries': 'fa-solid fa-cart-shopping',
        'Rent': 'fa-solid fa-house',
        'Transport': 'fa-solid fa-car',
        'Shopping': 'fa-solid fa-bag-shopping',
        'Entertainment': 'fa-solid fa-film',
        'Subscriptions': 'fa-solid fa-rotate',
        'Utilities': 'fa-solid fa-bolt',
        'Recharge': 'fa-solid fa-mobile-screen-button',
        'Healthcare': 'fa-solid fa-heart-pulse',
        'Education': 'fa-solid fa-graduation-cap',
        'Travel': 'fa-solid fa-plane',
        'Fitness': 'fa-solid fa-dumbbell',
        'EMI & Loans': 'fa-solid fa-credit-card',
        'Others': 'fa-solid fa-ellipsis',
    }

    # Create or update income categories
    for name, icon in income_categories.items():

        Category.objects.using(db_alias).update_or_create(
            name=name,
            defaults={
                'category_type': 'income',
                'icon': icon,
            }
        )

    # Create or update expense categories
    for name, icon in expense_categories.items():

        Category.objects.using(db_alias).update_or_create(
            name=name,
            defaults={
                'category_type': 'expense',
                'icon': icon,
            }
        )


class Migration(migrations.Migration):

    dependencies = [
        ('expenses', '0008_alter_category_options_category_category_type_and_more'),
    ]

    operations = [
        migrations.RunPython(
            populate_categories,
            migrations.RunPython.noop
        ),
    ]